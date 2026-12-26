# Chapter 1: Linear Regression

> "All models are wrong, but some are useful."
> — George Box

In volume I, you learned to **describe** data (chapter 3: means, correlations) and to **compare** groups (Student and Welch tests). But the owner rarely asks questions that simple. She is more likely to ask:

- "**How much** does a 50-year-old customer who came through Social spend, *compared with* a 30-year-old customer who came through the shop?"
- "When I say that Social customers spend less, is it really the **channel**, or is it because they are younger?"
- "If all I know about a new customer is their age and channel, **what order value** can I predict? With what margin of error?"

To answer, we need a tool that links **one quantity to be explained** to **several explanatory variables at the same time**, that measures the effect of each one *all else being equal*, and that says honestly how much confidence the figures deserve. That tool is **linear regression**, the workhorse of applied statistics: it is used every day, it lies at the heart of more sophisticated models (the next chapters and volume III), and understanding it thoroughly makes everything else easier.

## The path through this chapter

- **1.1 The linear model and least squares**: write the model, compute the coefficients (by hand, then in code), understand why the solution is the right one (projection, Gauss-Markov theorem), and interpret the coefficients, including with categorical variables and logarithmic transformations.
- **1.2 Inference on the coefficients**: standard errors, $t$ and $F$ tests, confidence intervals and prediction intervals: what can we conclude, and with how much uncertainty?
- **1.3 Diagnostics**: check that the model is not seriously wrong: residuals, leverage, influential observations, multicollinearity.
- **1.4 Variable selection and model comparison**: which variables should we keep? Overfitting, the AIC and BIC criteria, cross-validation, and the traps of automatic selection.
- ➕ **Going further**: **regularization** (Ridge, Lasso, Elastic Net, 1.5), **robust regression** (1.6), and **mixed-effects models** for grouped data (1.7).
- **Chapter summary**, then, in the **workbook**, the guided applications and solved exercises of chapter 1.

> 💡 **The common thread: what the shop's customers spend per order.** We work on **2,000 customers** of the shop, observed over one year (age, acquisition channel, city, spending, and so on) and, for some of them, on their answers to a short satisfaction survey. These data are **simulated** (fixed seed): we therefore know the truth, and at the end of the study we can **check** that the method recovers it. This is a luxury that real life never offers, and it makes it very instructive to look at what regression does well… or less well.

> 📦 **The data files.** This chapter reads `data/customers.csv` (one customer per row); in 1.3, `data/monthly_sales.csv` (120 months of sales); and, from 1.4 on, `data/satisfaction_survey.csv` (answers to eight satisfaction questions). In 1.7, a small extra dataset (`data/ch01-pickup-points.csv`, 30 pickup points) is simulated with a fixed seed: the file is supplied.

> 💡 **Tools, and the place of code.** We use `statsmodels` (the reference module for statistical models in Python: results tables, tests, diagnostics), `numpy` (to redo the calculations by hand), `scikit-learn` (for regularization) and `matplotlib`. A few calculations in R (`lm`, `lme4`) were used to check that we get exactly the same numbers in the other great language of statistics (section 4.2 of volume I). In this book, code appears only when it shows **how to use a tool**: the numerical checks, the simulations and the figures are produced by hidden code (but code that is run, and therefore reproducible: it is in the source files of the repository), and their results are quoted in the text. The full applications, step by step, are in the volume's **workbook**.

> 🧭 **Notation.** We write vectors in bold lowercase ($\mathbf y$, $\boldsymbol\beta$), matrices in bold uppercase ($\mathbf X$), $n$ for the number of observations and $p$ for the number of **columns** of $\mathbf X$ (constant included). If linear algebra feels like a distant memory, reread sections 1.1.2 (matrices) and 1.1.3 (eigenvalues) of volume I; for minimizing a function, see section 1.3 of the same volume.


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


In practice, software does not compute the inverse of $\mathbf X^\top\mathbf X$: it **solves** the system $\mathbf X^\top\mathbf X\,\boldsymbol\beta=\mathbf X^\top\mathbf y$, which is faster and above all **more accurate** (this is the lesson of section 1.5.4 of volume I on conditioning). Here is the result as a picture.


![Four orders, the least squares line and the residuals (vertical segments). The line is the one that minimizes the sum of the squares of these segments.](figures/ch01-line-4-points.png)

> 🧪 **Two properties worth noticing.** (1) The residuals sum to zero (up to rounding errors). (2) The product $\mathbf X^\top\mathbf e$ is zero, where $\mathbf e$ is the vector of residuals: the residuals are *orthogonal* to each column of $\mathbf X$. We prove both in 1.1.3, and they will play a central role.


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


The means of the $\hat\beta_j$ (2.978 and 20.003) are close to the true values (3 and 20: no bias). The observed variances (13.18 and 1.77) and the covariance (−4.41) are very close to those of $\sigma^2(\mathbf X^\top\mathbf X)^{-1}$ (13.5, 1.8 and −4.5). And dividing by $n-p$ gives a well-centered estimate of $\sigma^2$ (9.07 on average, for a true value of 9), whereas dividing by $n$ underestimates it by a factor of $(n-p)/n=1/2$ (4.54). The experiment confirms the theory.

### 1.1.6 Decomposing the variance, and the coefficient of determination $R^2$

How much does the model explain? Let us measure the spread of $\mathbf y$ around its mean with the **total sum of squares** $\text{TSS}=\sum_i(y_i-\bar y)^2$. Regression splits it into an explained part and a residual part.

> 📐 **Theorem (decomposition of the variance).** If the model contains a constant, then
> $$\underbrace{\sum_i(y_i-\bar y)^2}_{\text{TSS}}=\underbrace{\sum_i(\hat y_i-\bar y)^2}_{\text{ESS (explained)}}+\underbrace{\sum_i\hat\varepsilon_i^2}_{\text{RSS (residual)}}.$$
> *Proof.* Write $y_i-\bar y=(\hat y_i-\bar y)+\hat\varepsilon_i$ and square: the cross term is $2\sum_i(\hat y_i-\bar y)\hat\varepsilon_i=2\sum_i\hat y_i\hat\varepsilon_i-2\bar y\sum_i\hat\varepsilon_i$. The first piece is zero because $\hat{\mathbf y}=\mathbf X\hat{\boldsymbol\beta}$ is orthogonal to $\hat{\boldsymbol\varepsilon}$ (1.1.3), the second because the residuals sum to zero (the model has a constant). $\square$

The **coefficient of determination** is the share of the variance that is explained:

$$R^2=\frac{\text{ESS}}{\text{TSS}}=1-\frac{\text{RSS}}{\text{TSS}}\in[0,1].$$

One can show that $R^2$ is the **square of the correlation** between $\mathbf y$ and $\hat{\mathbf y}$: in simple regression, it is therefore the square of Pearson's correlation coefficient between $x$ and $y$ (volume I, section 3.1.7). For our four orders, $\text{TSS}=900+121+196+729=1946$ (the deviations of $y$ from its mean 52 are $-30,-11,14,27$) and $\text{RSS}=25.2$, so $R^2=1-25.2/1946\approx0.987$.


> ⚠️ **The limits of $R^2$.** (1) It **can only go up** when you add a variable, even an unrelated one: a high $R^2$ may be a sign of overfitting. The **adjusted $R^2$**, $R^2_{\text{adj}}=1-\dfrac{\text{RSS}/(n-p)}{\text{TSS}/(n-1)}$, corrects this flaw by comparing *unbiased* variances. (2) A low $R^2$ is not a failure: when the phenomenon is intrinsically noisy (the buying behavior of one person), an $R^2$ of 15% can already say a lot about the **average effects**. (3) A high $R^2$ proves neither that the model is correct nor that the relationship is causal. Remember Anscombe's quartet (volume I, section 3.1.7): four very different datasets give the same line and the same $R^2$. **Always draw.**

### 1.1.7 First study: the average order value of the shop's customers

Let us turn to the shop's data (simulated, remember): 2,000 customers. The owner is interested in the **average order value** (in \$) of the customers who ordered at least once during the year.


Of the 2,000 customers, 260 (13%) placed no order. Their average order value is set to 0 by convention: this 0 does not mean "an order worth nothing" but "no order". We **leave them out** of this study (this is a decision about scope, like the one in the volume I project); section 2.6 of the next chapter will show how to handle active customers and the others together.


This leaves 1,740 active customers. The order value is clearly **skewed** (a tail toward large orders; skewness of 1.44), whereas its logarithm is almost symmetric (0.11). As in volume I (section 3.1.5), this is a sign that we should work on the logarithm: the effects will then be **multiplicative** (a customer who is "10% more of a spender" spends 10% more, whatever their starting level), which is far more natural for amounts of money.


![The average order value is skewed (left); its logarithm is almost symmetric (right).](figures/ch01-order-value-log.png)

**Simple regression.** Let us start with a single variable: age (centered, so that the constant has a meaning: it will be the log order value of a 36-year-old customer).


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


> 📐 **Why it works (sketch).** Let $\mathbf M$ be the projection onto the orthogonal complement of the "channel" columns (and the constant). By the geometry of 1.1.4, the coefficient of a variable $\mathbf a$ in the model $[\text{channel},\mathbf a]$ is obtained by projecting $\mathbf y$ onto the part of $\mathbf a$ that lies outside the space spanned by the channel, namely $\mathbf M\mathbf a$: $\hat\beta_a=(\mathbf M\mathbf a)^\top\mathbf y/\|\mathbf M\mathbf a\|^2$. Since $\mathbf M$ is symmetric and idempotent, $(\mathbf M\mathbf a)^\top\mathbf y=(\mathbf M\mathbf a)^\top(\mathbf M\mathbf y)$: this is the slope of the regression of $\mathbf M\mathbf y$ on $\mathbf M\mathbf a$.

**Computing by hand what `statsmodels` does.** To come full circle with the previous sections, let us rebuild the coefficients of `m2` with the normal equations, from the matrix $\mathbf X$ built by `statsmodels`:


The two columns are identical: `statsmodels` does nothing magical, it solves the normal equations (in fact, through a more stable factorization). The condition number of $\mathbf X^\top\mathbf X$ (volume I, section 1.5.4) is above one thousand: that looks large, but it is mostly because centered age runs from $-18$ to $+37$ while the dummies are 0 or 1 (very different scales). It is not collinearity between variables; we will learn to diagnose that properly (VIF) in 1.3.5.

### 1.1.8 Logarithms: interpreting and predicting

The choice of a transformation changes the **interpretation** of the coefficients. Here are the three most common cases (where $\beta$ is the coefficient of $x$):

| Model | How to read the coefficient $\beta$ |
|---|---|
| $y=\beta_0+\beta x$ (level-level) | +1 unit of $x$ ⇒ $y$ changes by $\beta$ units |
| $\log y=\beta_0+\beta x$ (log-level) | +1 unit of $x$ ⇒ $y$ is multiplied by $e^\beta$, a change of **≈ $100\,\beta$%** if $\beta$ is small (exactly $100(e^\beta-1)$%) |
| $\log y=\beta_0+\beta\log x$ (log-log) | +1% of $x$ ⇒ $y$ changes by about $\beta$%: $\beta$ is an **elasticity** |

> ⚠️ **"≈ 100 β%" is only true for small coefficients.** For $\beta=-0.34$ (Social), the approximation gives −34%, whereas the exact change is $100(e^{-0.34}-1)\approx-28.8$%. Beyond $|\beta|\approx0.1$, always use $e^\beta-1$.


**Predicting on the original scale: the back-transformation trap.** The model predicts a **log** order value. To get back to dollars, the obvious idea is to take the exponential: $\hat y=e^{\hat\mu}$. But $e^{\hat\mu}$ predicts the **median** order value, not its **mean**, because the log-normal distribution is skewed.

> 📐 **Back-transformation.** If $\log y\sim\mathcal N(\mu,\sigma^2)$, then $\mathbb E[y]=e^{\mu+\sigma^2/2}$ (this is the moment generating function of the normal distribution: $\mathbb E[e^{Z}]=e^{\mu+\sigma^2/2}$ for $Z\sim\mathcal N(\mu,\sigma^2)$), whereas the median is $e^\mu$. So to predict the **mean** of an order value, you must multiply $e^{\hat\mu}$ by a correction factor $e^{s^2/2}$ (or, without assuming normality, by "Duan's factor" $\frac1n\sum_ie^{\hat\varepsilon_i}$).


Take shop customers aged about 36. The observed mean (\$74.33) is much closer to the **corrected** predictions (\$72.91 and \$72.96) than to $e^{\hat\mu}$ (\$68.08): ignoring the correction leads you to underestimate the mean order value systematically (here by several dollars). Multiplied by thousands of customers, that becomes a serious gap in a budget forecast.

### 1.1.9 Interactions: when one effect depends on another

In `m2`, the effect of age is assumed to be **the same** for all three channels. But perhaps age matters more among Social customers than among shop customers? We test this by adding an **interaction**: the product of age and the channel dummies.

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


## 1.2 Inference on the coefficients

> 💡 **Intuition.** The coefficients of `m2` (−0.34 for Social, +0.009 per year of age…) are computed from **one** sample of 1,740 customers. With another sample, we would have obtained other values. The question of inference is: *by how much could these figures move?* and therefore *what can we say about the true value?* This is exactly the spirit of chapter 3 of volume I (confidence intervals, tests), now applied to each coefficient of a model.

We start from the same data as in 1.1: the 1,740 active customers, and the models `m1` (age), `m2` (age and channel) and `m3` (with interaction), already fitted.


### 1.2.1 The distribution of the estimators under normality

In 1.1.5, we established the expected value and the variance of $\hat{\boldsymbol\beta}$. To build exact tests and intervals, we need its whole **distribution**: this is the role of assumption H5 (normal errors).

> 📐 **Theorem 3.** Under H1 to H5:
> 1. $\hat{\boldsymbol\beta}\sim\mathcal N\big(\boldsymbol\beta,\ \sigma^2(\mathbf X^\top\mathbf X)^{-1}\big)$;
> 2. $\dfrac{(n-p)\,s^2}{\sigma^2}=\dfrac{\text{RSS}}{\sigma^2}\sim\chi^2_{n-p}$;
> 3. $\hat{\boldsymbol\beta}$ and $s^2$ are **independent**.
>
> *Proof.* (1) We saw that $\hat{\boldsymbol\beta}=\boldsymbol\beta+\mathbf A\boldsymbol\varepsilon$ with $\mathbf A=(\mathbf X^\top\mathbf X)^{-1}\mathbf X^\top$: it is a linear transformation of a Gaussian vector, hence a Gaussian vector, with expected value $\boldsymbol\beta$ and variance $\sigma^2\mathbf A\mathbf A^\top=\sigma^2(\mathbf X^\top\mathbf X)^{-1}$.
> (3) The residual is $\hat{\boldsymbol\varepsilon}=(\mathbf I-\mathbf H)\boldsymbol\varepsilon$. The pair $(\hat{\boldsymbol\beta},\hat{\boldsymbol\varepsilon})$ is Gaussian (a linear transformation of $\boldsymbol\varepsilon$), and its cross-covariance is $\operatorname{Cov}(\mathbf A\boldsymbol\varepsilon,(\mathbf I-\mathbf H)\boldsymbol\varepsilon)=\sigma^2\mathbf A(\mathbf I-\mathbf H)^\top=\sigma^2(\mathbf X^\top\mathbf X)^{-1}\mathbf X^\top(\mathbf I-\mathbf H)=\mathbf 0$, because $\mathbf X^\top(\mathbf I-\mathbf H)=\mathbf 0$ (1.1.4). For **jointly** Gaussian vectors, zero covariance ⇔ independence. Since $s^2$ depends only on $\hat{\boldsymbol\varepsilon}$, we get (3).
> (2) $\text{RSS}/\sigma^2=(\boldsymbol\varepsilon/\sigma)^\top(\mathbf I-\mathbf H)(\boldsymbol\varepsilon/\sigma)$, where $\boldsymbol\varepsilon/\sigma\sim\mathcal N(\mathbf 0,\mathbf I_n)$ and $\mathbf I-\mathbf H$ is an orthogonal projection of rank $n-p$. In an orthonormal basis adapted to the projection, this is the sum of the squares of $n-p$ independent $\mathcal N(0,1)$ variables: a $\chi^2_{n-p}$ distribution (Cochran's theorem). $\square$

For one coefficient $\beta_j$, formula (1) gives $\hat\beta_j\sim\mathcal N(\beta_j,\ \sigma^2c_{jj})$, where $c_{jj}$ is the $j$-th diagonal element of $(\mathbf X^\top\mathbf X)^{-1}$. Since $\sigma$ is unknown, we replace it with $s$: the **standard error** of $\hat\beta_j$ is $\operatorname{se}(\hat\beta_j)=s\sqrt{c_{jj}}$. And the ratio of a standard normal variable to the square root of an independent $\chi^2$ divided by its degrees of freedom follows a Student distribution (volume I, section 3.3.3):

$$\boxed{\;T_j=\frac{\hat\beta_j-\beta_j}{\operatorname{se}(\hat\beta_j)}\;\sim\;t_{n-p}\;}$$

Rebuilding the `statsmodels` table for `m2` by hand, column by column, is an excellent exercise (workbook, application 1.3). With $s=0.3705$ and the Student quantile $t_{1736,\,0.975}=1.961$ (almost 1.96: $n-p=1{,}736$ is large), we get exactly the software's table:

```text
                         coef  std err         t  P>|t|  CI low  CI high
Intercept              4.2206   0.0175  241.3693    0.0  4.1863   4.2549
C(channel)[T.Website] -0.1571   0.0231   -6.8065    0.0 -0.2024  -0.1119
C(channel)[T.Social]  -0.3368   0.0225  -14.9770    0.0 -0.3809  -0.2927
a                      0.0092   0.0008   10.8618    0.0  0.0075   0.0108

identical to statsmodels: True True True
s = 0.3705 | quantile t(n-p, 97.5%) = 1.9613  (almost 1.96: n - p = 1736 is large)
```

Each column now has a clear origin: the standard error comes from $s\sqrt{c_{jj}}$; the $t$ statistic is the ratio coefficient / standard error; the p-value is the probability that a Student variable with $n-p$ degrees of freedom exceeds $|t|$ in absolute value; and the confidence interval is $\hat\beta_j\pm t_{n-p,\,0.975}\operatorname{se}(\hat\beta_j)$ (the construction of volume I, section 3.3.3, applied to each coefficient).

### 1.2.2 Testing a coefficient, reading an interval

The **Student test** of a coefficient tests $H_0:\beta_j=0$ against $H_1:\beta_j\neq0$: "once the other variables are taken into account, does this variable add any information?" The statistic is $t_j=\hat\beta_j/\operatorname{se}(\hat\beta_j)$, and we reject $H_0$ at the 5% level if $|t_j|>t_{n-p,\,0.975}\approx1.96$.

In the table above, the three coefficients for channel and age have $|t|$ values far above 1.96 (the smallest, for the Website, is about 7), so the p-values are tiny. They are displayed as `0.000` in the `statsmodels` table (which means "less than 0.0005", not "exactly zero"), and as `0.0` in our table rounded to four decimals.

> ⚠️ **Reminders from volume I, applied here.** (1) A p-value is **not** the probability that $H_0$ is true (3.5.2). (2) "Significant" does not mean "important" (3.5.3): with 1,740 customers, even a very small effect would be detected. So always read **the estimate and its interval**, not just the test. (3) If you test many coefficients, beware of false positives (3.5.5): we will come back to this in 1.4.

The **confidence interval** is far more informative than the p-value. For Social, the interval on the log order value is about $[-0.381,\ -0.293]$. Taking the exponential (an increasing function preserves the bounds), we get a **range for the multiplicative effect**: for the Website, −14.5% (95% interval: −18.3% to −10.6%); for Social, −28.6% (−31.7% to −25.4%); and for ten more years of age, +9.6% (+7.8% to +11.4%).


So the honest sentence to pass on to the owner is: "*at equal age, a customer who came through Social spends about 29% less per order than a shop customer; with 95% confidence, the true difference lies between 25% and 32% less*". And for age: "*ten more years are associated with an order value 8 to 11% higher*".

**A test can also bear on a combination of coefficients.** For example: "do the Website and Social have the same order value (at equal age)?" The hypothesis is $H_0:\beta_{\text{Website}}-\beta_{\text{Social}}=0$, that is $H_0:\mathbf c^\top\boldsymbol\beta=0$ with $\mathbf c=(0,1,-1,0)^\top$. The variance of $\mathbf c^\top\hat{\boldsymbol\beta}$ is $\sigma^2\mathbf c^\top(\mathbf X^\top\mathbf X)^{-1}\mathbf c$: the covariances between coefficients **matter** (reading the two standard errors in the table is not enough). Here, the estimated difference is 0.180 (standard error 0.021), so $t\approx8.7$: at equal age, Website customers spend significantly more than Social customers.


### 1.2.3 The $F$ test: testing several coefficients at once

How can we test whether the **channel** matters, when it appears as *two* coefficients (`Website` and `Social`)? Two separate $t$ tests do not answer the question (and they multiply the risk of a false positive). We use an **$F$ test for nested models**: we compare the full model $M_1$ (with $p_1$ parameters) with the reduced model $M_0$ (with $p_0<p_1$ parameters, obtained by imposing $q=p_1-p_0$ constraints, for example "both channel coefficients are zero").

> 📐 **Fisher's statistic.** Let $\text{RSS}_0$ and $\text{RSS}_1$ be the residual sums of squares of the two models (the reduced model never fits better: $\text{RSS}_0\ge\text{RSS}_1$). Then
> $$F=\frac{(\text{RSS}_0-\text{RSS}_1)/q}{\text{RSS}_1/(n-p_1)}\ \sim\ F_{q,\;n-p_1}\quad\text{under }H_0 .$$
> *Why this distribution?* Let $\mathbf H_0$ and $\mathbf H_1$ be the hat matrices of the two models (the image of $\mathbf H_0$ is contained in that of $\mathbf H_1$). Under $H_0$, the true mean $\mathbf X\boldsymbol\beta$ belongs to the small subspace, so $\text{RSS}_0-\text{RSS}_1=\boldsymbol\varepsilon^\top(\mathbf H_1-\mathbf H_0)\boldsymbol\varepsilon$ and $\text{RSS}_1=\boldsymbol\varepsilon^\top(\mathbf I-\mathbf H_1)\boldsymbol\varepsilon$. The matrices $\mathbf H_1-\mathbf H_0$ and $\mathbf I-\mathbf H_1$ are projections orthogonal to each other, of ranks $q$ and $n-p_1$: by Cochran's theorem, these are two **independent** variables with distributions $\sigma^2\chi^2_q$ and $\sigma^2\chi^2_{n-p_1}$. Their ratio, once each is divided by its degrees of freedom, follows a Fisher distribution by definition. $\square$
>
> The intuition is crystal clear: the numerator measures **how much the fit gets worse** (per constraint) when the variables are removed; the denominator is the noise scale of the full model. If removing the variables makes things no worse than noise would, $F$ is close to 1.


We find $\text{RSS}_0=269.94$, $\text{RSS}_1=238.30$ and $q=2$, so $F\approx115.3$ (a p-value of the order of $10^{-47}$): the calculation by hand agrees with the `anova_lm` function of `statsmodels`. Taken as a whole, the channel is therefore **highly significant**.

The same tool answers other questions:

- **The overall test** of the results table (`F-statistic` in `summary()`) compares the full model with the model reduced to the **constant alone**: "is at least one explanatory variable useful?"
- **The age × channel interaction** (1.1.9): `m3` against `m2`, with $q=2$ constraints ("both slope differences are zero").
- **A special case**: when $q=1$, $F=t^2$ (the $F$ test of a single coefficient is the square of the $t$ test).


For the interaction, $F\approx0.11$ and the p-value is 0.90: nothing suggests that the effect of age differs from one channel to another, and the simpler model `m2` is enough. The other two checks work out as expected: for $q=1$, the square of the $t$ statistic for age (117.98) is exactly the $F$ for removing it, and the overall test of `m2` gives $F\approx114.9$.

> 🧪 **What happens if the errors are not normal?** For a large sample, the central limit theorem (volume I, section 2.4.3) ensures that $\hat{\boldsymbol\beta}$ is approximately normal even if the errors are not, so the $t$ and $F$ tests remain *approximately* valid (with their asymptotic distributions). For a small sample with very skewed errors, it is better to use the **bootstrap** (see below).

### 1.2.4 Confidence interval and prediction interval

Two very different questions hide behind the word "predict":

1. **What is the mean order value** of 25-year-old Social customers? Here we estimate an **expected value** $\mathbf x_0^\top\boldsymbol\beta$: we want a **confidence interval for the mean**.
2. **What will the order value be** for *one* new 25-year-old Social customer? Here we forecast an **observation** $y_0=\mathbf x_0^\top\boldsymbol\beta+\varepsilon_0$: we want a **prediction interval**, which is wider, because we must add the individual noise $\varepsilon_0$.

> 📐 **The two formulas.** The predicted value is $\hat y_0=\mathbf x_0^\top\hat{\boldsymbol\beta}$, with variance $\sigma^2\,\mathbf x_0^\top(\mathbf X^\top\mathbf X)^{-1}\mathbf x_0$. Let $h_0=\mathbf x_0^\top(\mathbf X^\top\mathbf X)^{-1}\mathbf x_0$ (the "leverage" of the point $\mathbf x_0$). Then
> $$\text{CI for the mean:}\ \ \hat y_0\pm t_{n-p,\,0.975}\;s\sqrt{h_0},\qquad\text{prediction interval:}\ \ \hat y_0\pm t_{n-p,\,0.975}\;s\sqrt{1+h_0}.$$
> In the second case, the forecast error is $y_0-\hat y_0=\varepsilon_0-\mathbf x_0^\top(\hat{\boldsymbol\beta}-\boldsymbol\beta)$: a combination of two **independent** terms ($\varepsilon_0$ is a new noise, independent of the sample), hence the variance $\sigma^2(1+h_0)$.

**By hand, on the four orders of 1.1.1.** What amount should we predict for an order of **5 items**? We have $\hat y_0=3+19.6\times5=101$ dollars, $s^2=\text{RSS}/(n-p)=25.2/2=12.6$, and $\mathbf x_0=(1,5)^\top$ gives $h_0=\frac1{20}(30-2\cdot10\cdot5+4\cdot25)=\frac{30}{20}=1.5$ (using $(\mathbf X^\top\mathbf X)^{-1}=\frac1{20}\begin{pmatrix}30&-10\\-10&4\end{pmatrix}$). With $n-p=2$ degrees of freedom, $t_{2,\,0.975}\approx4.303$. The CI for the mean is $101\pm4.303\sqrt{12.6\times1.5}\approx101\pm18.7$; the prediction interval is $101\pm4.303\sqrt{12.6\times2.5}\approx101\pm24.1$. The software gives the same bounds: from 82.3 to 119.7 for the mean, from 76.9 to 125.1 for one observation.


These intervals are huge because $n=4$ and because $x_0=5$ lies **outside the range** of the data ($1$ to $4$): $h_0=1.5$ is large. This is a general property: $h_0$ **grows as $\mathbf x_0$ moves away from the center of the data**, so uncertainty explodes when you **extrapolate**.

**On the shop's customers.** For customers who came through Social, let us draw the scatter plot of log order value against age, with the line fitted by `m2`, the confidence band for the mean and the prediction band.


![Social customers: log order value by age. The blue band (confidence interval for the mean) is narrow; the orange band (prediction for one customer) is much wider and contains about 95% of the points.](figures/ch01-prediction-bands.png)

Two observations. The **confidence** band is narrow and tightens around the average age (where $h_0$ is smallest), while it flares out at the extreme ages. The **prediction** band is almost parallel to the line and very wide: it is dominated by the "$1$" term (the individual noise), which **nothing** can reduce, not even an infinite sample. Remember: *you can know the mean order value of a group very precisely, and still predict the order value of one person very poorly*.

In dollars, we simply apply the exponential to the bounds (the transformation is increasing). For a 25-year-old Social customer, here is the `statsmodels` call that provides everything:

```python
profile = pd.DataFrame({"a": [25 - 36], "channel": pd.Categorical(["Social"], categories=["Shop", "Website", "Social"])})
pred = m2.get_prediction(profile).summary_frame(alpha=0.05)
print(pred.round(3).T)      # mean_ci_*: confidence for the mean; obs_ci_*: prediction for one customer
```
<!--output-->
```text
                   0
mean           3.783
mean_se        0.017
mean_ci_lower  3.750
mean_ci_upper  3.816
obs_ci_lower   3.056
obs_ci_upper   4.510
```


The predicted log order value is 3.783, that is a **median** order value of \$43.9 (95% confidence interval: \$42.5 to \$45.4). A new 25-year-old Social customer will have, with 95% confidence, an order value between \$21.2 and \$91.0. Notice the vocabulary: the exponential of the bounds of the CI for $\mathbb E[\log y]$ gives an interval for the **median** of $y$ (not for its mean, see 1.1.8). The prediction interval transforms without any difficulty, because it concerns an observation.

### 1.2.5 Checking the theory by simulation: the coverage of the intervals

All of this rests on H1-H5. What is "95% confidence" really worth? Let us check it the way we check a theorem experimentally: by **repeating the experiment** a large number of times when we know the truth. We use the actual design matrix $\mathbf X$ of `m2` (the same 1,740 customers), true coefficients $\boldsymbol\beta^\star$ of our own choosing, and normal noise with standard deviation 0.37, and we generate 4,000 datasets. For each one, we build the 95% interval of every coefficient and check whether it contains the true value.


The 95% intervals cover the true value in about 95% of the datasets (94.4%, 95.1%, 94.8% and 95.0% for the four coefficients), and the $t$ statistic centered on the truth behaves like a Student distribution (zero mean, standard deviation close to 1). When the null hypothesis is true, the 5% $t$ test is wrong in about 5% of cases: exactly what the theory promises. **But** do not forget that this simulation **satisfies** H1 to H5 by construction. In real life, coverage depends on the quality of the model: that is the whole subject of section 1.3.

### 1.2.6 When you do not want to assume normality: the pairs bootstrap

The bootstrap of volume I (section 3.3.5) extends to regression: we draw **whole customers** at random, **with replacement** (the vector $(y_i,\mathbf x_i)$, hence the name "pairs bootstrap"), we refit the model on each resample, and we observe how much the coefficients vary. No formula, no normality assumption.


The two approaches give almost identical intervals (for Social: a standard error of 0.0225 from the formula versus 0.0216 from the bootstrap; an interval from −0.381 to −0.293 versus −0.379 to −0.293): here, the theoretical formula is reliable. The bootstrap becomes precious when the assumptions are doubtful (very skewed errors, a small sample, a complicated quantity of interest such as a ratio of coefficients).

### 1.2.7 Back to the owner's questions

We can now give honest answers to the three questions in the introduction to the chapter:

1. **"How much does a 50-year-old Social customer spend compared with a 30-year-old shop customer?"** This is a linear combination of coefficients: the channel effect (−0.34) plus 20 years of age (+20 × 0.009). Its confidence interval comes from the variance formula for a combination (1.2.2).
2. **"Is it the channel or age?"** The $F$ test for the channel is highly significant **at equal age** (1.2.3): age is not the explanation. And vice versa.
3. **"What order value should we predict for a new customer?"** A prediction interval, and a wide one (1.2.4).


So a 50-year-old Social customer spends, in terms of the geometric mean, about **14% less** per order than a 30-year-old shop customer: the 20 extra years of age make up for slightly more than half of the channel gap. This comparison of two precise profiles, with its interval (from −19% to −9%), is typically what a simple comparison of group means cannot give you.

> 📒 **Practice.** Workbook, chapter 1: applications 1.3 and 1.4, exercises 1.4 and 1.5.

> ✅ **Key takeaways (1.2).**
> - Under H1-H5, $\hat{\boldsymbol\beta}\sim\mathcal N(\boldsymbol\beta,\sigma^2(\mathbf X^\top\mathbf X)^{-1})$, $\text{RSS}/\sigma^2\sim\chi^2_{n-p}$, and the two are independent. Hence $T_j=(\hat\beta_j-\beta_j)/\operatorname{se}(\hat\beta_j)\sim t_{n-p}$ with $\operatorname{se}(\hat\beta_j)=s\sqrt{c_{jj}}$.
> - The **$t$ test** tests one coefficient; the **$F$ test** for nested models, $F=\frac{(\text{RSS}_0-\text{RSS}_1)/q}{\text{RSS}_1/(n-p_1)}$, tests $q$ constraints at once (for example a whole categorical factor, or an interaction). For $q=1$, $F=t^2$.
> - Prefer **confidence intervals** to p-values alone; on the log scale, transform the bounds with $e^{(\cdot)}$ to speak in percentages.
> - The **confidence interval for the mean** ($\hat y_0\pm t\,s\sqrt{h_0}$) and the **prediction interval** ($\hat y_0\pm t\,s\sqrt{1+h_0}$) answer two different questions; the second cannot shrink below the individual noise, and both **widen when you extrapolate**.
> - A simulation confirms that "95%" really does mean 95% coverage… **when the model is correct**; the pairs bootstrap is an alternative without a normality assumption.


## 1.3 Diagnostics: can we trust the model?

> 💡 **Intuition.** Software produces a table of coefficients whatever you feed it, even if the model is absurd. The p-values and intervals of 1.2 are valid **only if assumptions H1 to H5 are roughly true**. Running diagnostics is giving the model a medical check-up: we look at what is left *after* the fit (the residuals), because the errors of a well-specified model should contain **no structure**. If you see a curve, a funnel or an isolated point in the residuals, the model has missed something.

We take up the data of the previous sections again (the models `m2` on the log of the order value and `m_level` on the order value in dollars), and we also load the shop's **monthly sales** (120 months), which will be our second field of observation.


### 1.3.1 Residuals: raw, standardized, studentized

The raw residual $\hat\varepsilon_i=y_i-\hat y_i$ approximates the error $\varepsilon_i$. But be careful: the residuals **do not all have the same variance**, even when the true errors do.

> 📐 **Variance of a residual.** We saw (1.1.5) that $\hat{\boldsymbol\varepsilon}=(\mathbf I-\mathbf H)\boldsymbol\varepsilon$. So
> $$\operatorname{Var}(\hat{\boldsymbol\varepsilon})=(\mathbf I-\mathbf H)\,\sigma^2\mathbf I\,(\mathbf I-\mathbf H)^\top=\sigma^2(\mathbf I-\mathbf H),\qquad\text{that is}\qquad\operatorname{Var}(\hat\varepsilon_i)=\sigma^2(1-h_{ii}),$$
> where $h_{ii}$ is the $i$-th diagonal element of the hat matrix (the **leverage** of observation $i$, studied below).

A high-leverage point "attracts" the line toward itself: its residual is mechanically smaller. To compare residuals with one another, we **standardize** them:

| Residual | Formula | Use |
|---|---|---|
| raw | $\hat\varepsilon_i=y_i-\hat y_i$ | basic calculation |
| **standardized** (*internally studentized*) | $r_i=\dfrac{\hat\varepsilon_i}{s\sqrt{1-h_{ii}}}$ | variance ≈ 1 for all: comparable |
| **externally studentized** | $t_i=\dfrac{\hat\varepsilon_i}{s_{(i)}\sqrt{1-h_{ii}}}$ | $s_{(i)}$ = standard deviation estimated **without** observation $i$; follows exactly a $t_{n-p-1}$ distribution if the model is correct: used to **test** whether $i$ is an outlier |

Take the four orders of 1.1.1: leverages 0.7, 0.3, 0.3, 0.7; raw residuals −0.6, −1.2, +4.2, −2.4; residual standard deviation $s=\sqrt{12.6}\approx3.55$. The formula gives the standardized residuals $-0.309$, $-0.404$, $+1.414$ and $-1.234$, and `statsmodels` finds exactly the same values. Notice that the last point (leverage 0.7) has a raw residual of −2.4 which, once standardized, weighs almost as much as that of point C.


For the externally studentized residual, there is no need to run $n$ regressions: $s_{(i)}^2=\big(\text{RSS}-\hat\varepsilon_i^2/(1-h_{ii})\big)/(n-p-1)$ (a classic result, which `statsmodels` also uses). We will check it in 1.3.4 on a slightly richer example. On these *four* points, by the way, it breaks down for order C: the other three points $(1,22),(2,41),(4,79)$ are **exactly aligned** (slope 19), so $s_{(C)}=0$ and the statistic would be infinite. This is a good illustration of the fact that an outlier test needs more points than that.

### 1.3.2 Residual plots: look before you test

Three plots are enough to spot the essentials:

1. **Residuals against fitted values**: should look like a **cloud with no structure**, centered on 0. A **curve** points to nonlinearity (H1); a **funnel** (spread that increases), to a non-constant variance (H4).
2. **Quantile-quantile (Q-Q) plot of the standardized residuals**: the points should follow the diagonal if the errors are normal (H5). A tail that bends away indicates skewness or extreme values.
3. **Scale-location plot** ($\sqrt{|r_i|}$ against fitted values): an upward trend confirms a non-constant variance.

Let us put **two models of the same phenomenon** in competition: the order value in dollars (`m_level`) and its logarithm (`m2`). The first is the one we would write "naturally"; the second is the one we chose in 1.1.7 because the order value is skewed. The diagnostics will tell us whether that choice was justified.


![Diagnostics compared. Top row: model on the order value in \$ (skewed residuals, increasing spread, heavy right tail). Bottom row: model on the log of the order value (even cloud, points aligned on the diagonal). The orange curve is a local smoother; in the Q-Q plots, the orange line is the diagonal.](figures/ch01-diagnostics-level-log.png)

The difference is clear. For the order value in dollars (top row), the residuals are very **skewed**: a scattering of very high points (up to 7 standard deviations) but none that low, and the Q-Q plot shows a **right tail that rises steeply** and a left tail that is too short. The spread also increases with the fitted value: the smoother on the scale-location plot climbs from 0.6 to about 0.85 (the funnel is modest to the eye, but the Breusch-Pagan test below is not fooled). For the log of the order value (bottom row), the cloud is even, the orange smoother stays roughly flat, and the points follow the diagonal. So the logarithmic transformation was no cosmetic detail: it makes the model **valid**.

> 💡 **Why the log solves the problem.** When effects are **multiplicative** ($y=\mu\cdot\eta$ with $\eta$ a random factor around 1), the standard deviation of $y$ is proportional to its mean $\mu$: large orders fluctuate more than small ones, which is exactly the funnel we observed. Taking logarithms, $\log y=\log\mu+\log\eta$: the noise becomes **additive**, with constant variance.

### 1.3.3 Diagnostic tests (and why they do not replace plots)

Tests put into formal terms what the eye sees.

**Non-constant variance: the Breusch-Pagan test.** The idea: if the variance depends on the explanatory variables, then the squared residuals $\hat\varepsilon_i^2$ (rough estimates of the variance) should be **predictable** from $\mathbf X$. So we regress $\hat\varepsilon_i^2$ on the same variables; if this regression has a non-negligible $R^2$, we reject homoscedasticity. The statistic is $\text{LM}=n\,R^2_{\text{aux}}\sim\chi^2_{p-1}$ under $H_0$ (constant variance), for large $n$. Let us compute it by hand for both models and compare with `statsmodels`:


For the model in dollars, `LM` is 35.9 (p-value of $8\times10^{-8}$): homoscedasticity is clearly rejected. For the model in logarithms, `LM` is 1.92 (p-value of 0.59): it is not rejected. The calculation by hand agrees with `statsmodels`.

**Normality of the errors.** The Shapiro-Wilk test and the Jarque-Bera test (based on skewness and kurtosis, volume I, section 3.7.5) compare the residuals with a normal distribution. With a large $n$, they detect tiny departures of no practical importance: the Q-Q plot remains the main tool. Here, the skewness of the residuals is 1.40 in dollars (excess kurtosis of 3.84) versus 0.11 (−0.06) in logarithms; both tests very clearly reject normality for the model in dollars (p-values below $10^{-28}$) and do not reject it for the model in logarithms (0.23 and 0.16).


**Autocorrelation of the errors (H4: uncorrelated errors).** When observations are ordered in time, successive errors may resemble each other. The **Durbin-Watson** test measures this: $\text{DW}=\dfrac{\sum_{i\ge2}(\hat\varepsilon_i-\hat\varepsilon_{i-1})^2}{\sum_i\hat\varepsilon_i^2}\approx2(1-\hat\rho)$, where $\hat\rho$ is the first-order autocorrelation of the residuals. A value close to 2 indicates no autocorrelation; **below 2**, positive autocorrelation. Customers have no natural order, so this test makes no sense for them. Let us use the monthly sales instead, with a **simple trend** model $\text{sales}_t=\beta_0+\beta_1 t+\varepsilon_t$, first in levels and then in logarithms.


![Left: the residuals of the trend model on log sales form seasonal waves (they are not pure noise). Right: their autocorrelation, with very clear peaks at lags 12, 24 and 36 months.](figures/ch01-sales-residuals.png)

The two $R^2$ values are close (and not directly comparable, since the response is not the same: revenue in one case, its logarithm in the other), but only the log model has a constant variance (Breusch-Pagan: $p=0.889$, versus $0.004$ in levels). The Durbin-Watson value, identical for the two models to two decimals (this is not a copying error: the same time structure persists in both sets of residuals), is clearly below 2: the errors are **positively autocorrelated** ($\hat\rho\approx0.22$ from one month to the next). But the figure tells a much richer story than this single number. The Durbin-Watson test looks only at the **one-month lag**; yet the autocorrelation plot (right) shows three very clear peaks at lags **12, 24 and 36 months** (around 0.6), and negative troughs near 10 and 22 months. The cause can be identified: the **yearly seasonality** (the December peak comes back every year), absent from the trend model, ends up entirely in the residuals. So a single test can miss a massive structure: *always look at the full autocorrelation*.

When H4 (uncorrelated errors) is violated, the estimates remain unbiased, but **the standard errors are wrong** (usually too optimistic): the p-values of 1.2 can no longer be trusted. The remedy is not to patch up an ordinary regression, but to use the **time series models** of chapter 4 (section 4.1: autocorrelation and seasonal decomposition; section 4.2: seasonal ARIMA).

> ⚠️ **A test is not a diagnosis.** (1) With a large sample, a test rejects because of a tiny, harmless departure; with a small sample, it lets serious defects through. (2) A test does not tell you **how to fix things**. (3) Tests themselves rest on assumptions. The right reflex: **plot first**, then test to *confirm what you see*, and finally use your judgment about the size of the departure.

### 1.3.4 Leverage and influential observations

Some observations weigh much more than others in the fit. We must distinguish three notions that are often confused:

- An **outlier** has a **large** residual: the model explains it badly.
- A **high-leverage** point has **unusual** values of $\mathbf x$ (far from the center of the data): it *can* pull the line toward itself.
- An **influential** point changes the results **a lot** when it is removed. It typically has high leverage *and* sits off the trend of the others.

> 📐 **Leverage.** $h_{ii}=\mathbf x_i^\top(\mathbf X^\top\mathbf X)^{-1}\mathbf x_i$ is the $i$-th diagonal element of $\mathbf H$. Since $\hat y_i=\sum_jh_{ij}y_j$, we have $\partial\hat y_i/\partial y_i=h_{ii}$: it is **the weight of $y_i$ in its own prediction**. Properties: $\tfrac1n\le h_{ii}\le1$ (with a constant) and $\sum_ih_{ii}=\operatorname{tr}\mathbf H=p$, so the average leverage is $p/n$. Rule of thumb: a leverage above $2p/n$ is "high".
>
> **Cook's distance** combines residual and leverage:
> $$D_i=\frac{(\hat{\boldsymbol\beta}-\hat{\boldsymbol\beta}_{(i)})^\top\mathbf X^\top\mathbf X\,(\hat{\boldsymbol\beta}-\hat{\boldsymbol\beta}_{(i)})}{p\,s^2}=\frac{r_i^2}{p}\cdot\frac{h_{ii}}{1-h_{ii}},$$
> where $\hat{\boldsymbol\beta}_{(i)}$ is the estimator computed **without** observation $i$ and $r_i$ is the standardized residual. The first expression is the definition ("how far the fit moves if I remove $i$, in units of standard error"); the second is a computational shortcut that avoids $n$ regressions. The shortcut follows from the identity $\hat{\boldsymbol\beta}-\hat{\boldsymbol\beta}_{(i)}=(\mathbf X^\top\mathbf X)^{-1}\mathbf x_i\,\hat\varepsilon_i/(1-h_{ii})$ (the Sherman-Morrison formula for updating a matrix inverse).

**A small example to see it.** Six points: five nicely aligned on a line with a slope of about 2, and a sixth, **far to the right** ($x=12$), which departs from the trend.


On these six points, the slope is 1.03 with all six points and 1.99 without the sixth. The leverage of the sixth point is 0.89 (average leverage $p/n=0.33$), its standardized residual only −1.99, and its Cook's distance 16.4 (versus 0.36 at most for the other five). Without it, the trend predicted 23.9 at $x=12$, whereas we observed 14.0. The calculation of the externally studentized residual without refitting agrees with `statsmodels`.

![A high-leverage point (red, x = 12) pulls the orange line toward itself. Without this point, the blue line follows the rest of the cloud and predicts about 24 at x = 12.](figures/ch01-leverage.png)

Note the lesson, which always comes as a surprise: **the influential point has a small raw residual**. Because the line is pulled toward it, its raw residual is modest (−1.07, smaller in size than those of two of the other points), even though the point is very far from what the trend of the other five predicted. It is given away by its **leverage** (close to 0.9, well above the average $p/n\approx0.33$) and its **Cook's distance**. A diagnosis based on raw residuals alone would have missed it. And Cook's formula, recovered here by refitting without each point, confirms the shortcut.

**On the shop's customers.** Let us apply these tools to the model `m2`. With 1,740 customers, a single customer weighs almost nothing:

```python
infl = m2.get_influence()
h, cook = infl.hat_matrix_diag, infl.cooks_distance[0]
print(f"max leverage = {h.max():.4f} | max Cook = {cook.max():.4f} | customers with Cook > 4/n: {(cook > 4 / len(h)).sum()}")
```
<!--output-->
```text
max leverage = 0.0089 | max Cook = 0.0067 | customers with Cook > 4/n: 84
```


No customer has a worrying leverage or Cook's distance. The largest leverage (0.0089) is admittedly about four times the average leverage (0.0023), but it is still below 1% (no customer weighs even 1% in their own prediction), and the maximum Cook's distance (0.0067) is more than a hundred times below the warning threshold of 1. Two remarks on method:

- The threshold "$D_i>4/n$" is a **screening rule**, not a test: with a large $n$ it always flags some points (here about 5% of the customers), simply because some points are always a little further out than others. What matters is that **none** stands apart from the pack. Look at the values, not just the threshold.
- The test on externally studentized residuals, adjusted for the number of tests (**Bonferroni** correction, volume I, section 3.5.5), is a genuine outlier test. The largest absolute value (about 3.73) has a raw p-value of 0.0002, but among 1,740 observations we expect to see such values: after the Bonferroni correction, the adjusted p-value is 0.35, nothing significant.

> 💡 **What should you do with an influential observation?** Do **not** delete it automatically. (1) Check that it is not a **data entry error** (an order value of \$5,000 instead of \$50). (2) If it is genuine, look at how the conclusions change **with and without** it, and report both. (3) If it reflects a real but rare phenomenon, consider a **robust** method (section 1.6). Removing a point "because it is in the way" is one of the most common forms of unintentional falsification.

### 1.3.5 Multicollinearity: when two variables say the same thing

If two explanatory variables are almost redundant, the model cannot **tell their effects apart**. The predictions stay good, but the individual coefficients become **unstable** and their standard errors explode.

> 📐 **Why the standard errors explode.** By the Frisch-Waugh-Lovell theorem (1.1.7), the coefficient of the variable $\mathbf x_j$ is the slope of the regression on the part of $\mathbf x_j$ that the other variables do not explain, namely $\tilde{\mathbf x}_j=\mathbf M_{-j}\mathbf x_j$ (the residuals of the regression of $\mathbf x_j$ on the other columns). So
> $$\operatorname{Var}(\hat\beta_j)=\frac{\sigma^2}{\|\tilde{\mathbf x}_j\|^2}=\frac{\sigma^2}{\text{TSS}_j\,(1-R_j^2)},$$
> where $\text{TSS}_j=\sum_i(x_{ij}-\bar x_j)^2$ and $R_j^2$ is the $R^2$ of the regression of $\mathbf x_j$ on the other explanatory variables. When $R_j^2\to1$ (collinearity), the part of $\mathbf x_j$ that is "its own" vanishes and the variance explodes. The **variance inflation factor** is
> $$\text{VIF}_j=\frac{1}{1-R_j^2}.$$
> Rules of thumb: $\text{VIF}>5$: keep an eye on it; $\text{VIF}>10$: a problem.

**Let us provoke the problem.** We add to the model `m2` the age **expressed in months**, measured with a little noise (customers give their age "roughly"; the age in months is almost exactly $12\times$ the age in years):


The predictions are just as good (the $R^2$ barely moves), but look at the age coefficients: the standard error of `a` is multiplied by more than forty, and the coefficient itself has become **negative** and non-significant, even though we know that the effect of age is positive. The two variables are "fighting" over the same effect. Their VIFs, around 1,800, say so unambiguously, while those of the channel variables stay low (1.5). The **channel** coefficients, for their part, are almost untouched, because they are not correlated with this pair: multicollinearity damages only the coefficients of the variables involved.

**A sneakier collinearity: uncentered polynomial terms.** If we add the square of age to test for curvature, $\text{age}$ and $\text{age}^2$ are highly correlated (both grow together). **Centering** solves the problem:


The quadratic term is not significant in either case (its p-value is the same with or without centering, as it should be: we are describing the *same* model), but the VIFs drop from more than 30 to 1 after centering, which makes the coefficients readable. Age shows no detectable curvature: its relationship with the log order value does look linear (H1 is plausible).

> 💡 **What should you do about multicollinearity?** (1) **Remove** one of the redundant variables, or **combine** them into one (a mean, an index). (2) **Center** the variables before creating powers or interactions. (3) If you want to keep all the variables and the goal is **prediction**, **regularization** (Ridge, section 1.5) stabilizes the coefficients. (4) If the goal is to **interpret** one particular effect, you must accept that the effects of two almost identical variables cannot be separated: it is more honest to say so.

### 1.3.6 Non-constant variance: what can we do?

For `m_level`, we saw that the defect is clear. There are three remedies:

1. **Transform the response** (the logarithm, here: this is the preferred solution, because it makes the model more natural).
2. **Change the family of distributions** (generalized linear models, chapter 2: for example a Gamma regression, which assumes precisely that the standard deviation is proportional to the mean).
3. **Keep the model in levels and correct the standard errors** with the "heteroscedasticity-robust" method. This is useful when you want to stay on the original scale.

> 📐 **White's standard errors (the "sandwich").** If $\operatorname{Var}(\boldsymbol\varepsilon)=\boldsymbol\Omega$ is diagonal but with different $\sigma_i^2$, then $\hat{\boldsymbol\beta}$ remains unbiased, but its variance becomes
> $$\operatorname{Var}(\hat{\boldsymbol\beta})=(\mathbf X^\top\mathbf X)^{-1}\Big(\sum_i\sigma_i^2\,\mathbf x_i\mathbf x_i^\top\Big)(\mathbf X^\top\mathbf X)^{-1}$$
> (the "sandwich": two slices of bread $(\mathbf X^\top\mathbf X)^{-1}$ around the filling). We replace $\sigma_i^2$ with an estimator: $\hat\varepsilon_i^2$ (version **HC0**), or, more cautious for samples of moderate size, $\hat\varepsilon_i^2/(1-h_{ii})^2$ (version **HC3**). The classical formula $\sigma^2(\mathbf X^\top\mathbf X)^{-1}$ is just a special case (equal variances).

For `m_level`, let us compare the classical standard errors, the robust ones (HC3), and those of a pairs bootstrap (which makes no assumption about the variance):


The robust standard errors are closer to the bootstrap than the classical ones for the constant, the Website coefficient and the Social coefficient: the classical formula **underestimated** the uncertainty of these coefficients (by 10 to 12% for the constant and the Website; for the Website, 1.52 with the classical formula, 1.69 robust and 1.66 by bootstrap). For the age coefficient, everything agrees. The gap is not huge, but it goes in the direction the bootstrap confirms. In models where heteroscedasticity is stronger, it can be considerable.

### 1.3.7 Curvature and missing terms: reading partial residual plots

To detect a **nonlinear** relationship with one particular variable $x_j$, we plot the **partial residuals**: $\hat\varepsilon_i+\hat\beta_jx_{ij}$ against $x_{ij}$. If the relationship is linear, the cloud follows the line of slope $\hat\beta_j$; a systematic curvature suggests adding a term (a square, a logarithm, or a more flexible transformation, see the GAMs of section 2.5).


![Partial residuals for age: the local smoother (orange) follows the line of the model (dashed blue): no detectable curvature.](figures/ch01-partial-residuals.png)

The orange smoother hugs the blue line: linearity in age is acceptable (which the test of the quadratic term, above, confirmed). Note that the smoother drifts away slightly at the extreme ages, where there are few customers: this is sampling noise, not structure.

**Verdict on `m2`.** The model `log_order ~ a + C(channel)` passes the checks: plausible linearity, constant variance (Breusch-Pagan not significant), residuals close to normal, no influential observation, no collinearity between its variables. The intervals of 1.2 are therefore reliable. This is **not** proof that the model is "true" (important variables may be missing), only that its assumptions are not obviously violated.

> 📒 **Practice.** Workbook, chapter 1: application 1.5, exercises 1.6, 1.8 and 1.10.

> ✅ **Key takeaways (1.3).**
> - The residuals of a good model contain **no structure**. Look at: residuals against fitted values (curvature, funnel), Q-Q (normality), scale-location (variance).
> - $\operatorname{Var}(\hat\varepsilon_i)=\sigma^2(1-h_{ii})$: **standardize** (or studentize) the residuals before comparing them. A high-leverage point tends to have a **small** raw residual: do not trust residuals alone.
> - **Leverage** $h_{ii}$ (unusual values of $\mathbf x$), **residual** (gap from the prediction) and **influence** (how much the results change if the point is removed, **Cook's distance**) are three distinct notions. Never delete a point without investigating.
> - **VIF** $=1/(1-R_j^2)$ measures the variance inflation due to collinearity; **center** before creating powers.
> - If the variance is not constant: transform (log), change the family (GLM), or correct the standard errors (**sandwich**, HC3). If the errors are **autocorrelated** (time series): chapter 4.
> - A test (Breusch-Pagan, Shapiro, Durbin-Watson) **complements** a plot; it does not replace it.


## 1.4 Variable selection and model comparison

> 💡 **Intuition.** Faced with ten possible variables, which ones should you keep? Keeping them all seems prudent, but every useless variable adds **noise** to the estimation (the standard errors grow) and can lead to worse predictions than a simpler model would give. Conversely, leaving out a useful variable can introduce a **bias**. Choosing a model means finding the right compromise between **too simple** (it misses real effects) and **too complex** (it fits the chance features of the sample: this is *overfitting*). There are objective tools for this: information criteria (AIC, BIC), cross-validation, nested tests.

To have more variables to choose from, we add to the previous data the **satisfaction survey ratings**, from the file `data/satisfaction_survey.csv`: 60% of the customers answered it (at random), with eight questions rated from 1 to 5. Questions q1 to q4 are about the **products**, q5 to q8 about **service and delivery**; we turn them into two average scores.


We will work on these customers (table **`dfs`**): the active customers who answered the survey (1,212 respondents, of whom 1,076 are active customers). The question is: which variables (age, channel, city, welcome offer, product and service scores, curvature in age…) deserve a place in the model of the log order value?

### 1.4.1 Overfitting: fitting better is not predicting better

Recall what is at stake (volume I, chapter 3: bias and variance of an estimator). A very flexible model hugs the training data, noise included. To **see** it, let us run an experiment: we draw **40 customers** at random to train a polynomial model in age of degree 0, 1, 2…, 8, and we measure the error on the customers **not used** for training. We repeat this 300 times and average.


![Training error (blue) and error on new customers (orange) by degree of the polynomial, with 40 training customers. The training error only ever goes down; the prediction error is smallest at degree 1, then explodes (axis cut off).](figures/ch01-overfitting.png)

This is the classic picture of **overfitting**. The error on the training data (blue) **can only go down** as we add parameters. The error on new data (orange) reaches its minimum for a **simple** model (**degree 1**, with an error of 0.163: age explains only a small part of the variation, and the true relationship is linear), then **climbs back up**, gently at first, then at a **dizzying** rate: 1.44 at degree 5 and more than 12,000 at degree 8. This explosion comes from the fact that high-degree polynomials, fitted on 40 customers, swing wildly as soon as we leave the dense region of the data (some test customers have ages far more extreme than those in the training set): this is overfitting in its most spectacular form. The gap between the two curves measures the **optimism** of the training error. Remember: *you can never judge a model on the data that were used to fit it*; you need a measure corrected for optimism (information criteria) or a measure on data set aside (validation).

### 1.4.2 Information criteria: AIC and BIC

We want a score that rewards a good fit but **penalizes complexity**. The adjusted $R^2$ (1.1.6) is one, but statistics has something better to offer: criteria based on the **likelihood**.

> 📐 **The likelihood of the Gaussian linear model.** Under H5, the $y_i$ are independent with distribution $\mathcal N(\mathbf x_i^\top\boldsymbol\beta,\sigma^2)$. The log-likelihood is
> $$\ell(\boldsymbol\beta,\sigma^2)=-\frac n2\log(2\pi\sigma^2)-\frac{1}{2\sigma^2}\|\mathbf y-\mathbf X\boldsymbol\beta\|^2 .$$
> Maximizing it in $\boldsymbol\beta$ amounts to **minimizing the least squares**: the maximum likelihood estimator is $\hat{\boldsymbol\beta}$ (volume I, section 3.2.5). In $\sigma^2$, we get $\hat\sigma^2_{\text{ML}}=\text{RSS}/n$ (a factor $1/n$ and not $1/(n-p)$: the maximum likelihood estimator is biased, as we saw in 1.1.5). Substituting, the maximum value of the log-likelihood is
> $$\hat\ell=-\frac n2\Big(\log(2\pi)+\log\frac{\text{RSS}}n+1\Big).$$

We then penalize by the **number of estimated parameters** $k$. By convention (that of `statsmodels`), we count the $p$ coefficients: $k=p$. (Some software also counts $\sigma^2$, so $k=p+1$: this adds the **same constant** to every model, 2 for the AIC and $\log n$ for the BIC, without changing any ranking; but two programs may display different values for the same model.)

$$\boxed{\text{AIC}=-2\hat\ell+2k},\qquad\boxed{\text{BIC}=-2\hat\ell+k\log n}.$$

**Smaller = better.** The two criteria have the same form (fit + penalty), with a penalty per parameter of **2** for the AIC and $\log n$ for the BIC. As soon as $n\ge8$, $\log n>2$: the BIC is **stricter**, and so it tends to choose smaller models.

> 💡 **Where do they come from?** (1) The **AIC** (Akaike) estimates, up to a constant, the expected **predictive quality** of the model on new data: $-2\hat\ell$ is too optimistic (it is the training error), and one can show (asymptotically) that the average optimism is about $2k$, hence the correction. It aims at **prediction**. (2) The **BIC** (Schwarz) approximates the *posterior* probability of a model in a Bayesian approach (chapter 6); it is **consistent**: if the true model is among the candidates, it finds it with a probability that tends to 1 as $n$ grows, which the AIC does not guarantee (it tends to keep a few variables too many). The two may disagree: that is normal, they do not aim at the same thing.

For the age + channel model fitted on `dfs`, the calculation by hand gives a log-likelihood of −431.47, an AIC of 870.94 and a BIC of 890.87: exactly the `statsmodels` values.


> ⚠️ **Two precautions.** (1) You can compare the AIC/BIC of two models only if they are fitted **on exactly the same data and with the same response variable** (comparing the AIC of a model for $y$ with that of a model for $\log y$ makes no sense without a correction). (2) The absolute value of an AIC means nothing; only the **differences** count. A difference of less than 2 is negligible; of more than 10, very strong.

### 1.4.3 Cross-validation

Information criteria rest on assumptions (a well-specified model, a large sample). **Cross-validation** is more direct: we **simulate** prediction on new data by setting part of the data aside.

**$K$-fold.** We split the sample into $K$ groups (*folds*) of equal size (typically $K=10$). For each fold, we fit the model on the other $K-1$ and measure the prediction error on the fold left out. The average of the errors estimates the generalization error.

**Leave-one-out and the PRESS formula.** If $K=n$ (one customer per fold), we speak of *leave-one-out*. For linear regression, there is no need to run $n$ fits:

> 📐 **Theorem (PRESS).** The prediction error for observation $i$ by the model fitted **without it** is $y_i-\mathbf x_i^\top\hat{\boldsymbol\beta}_{(i)}=\dfrac{\hat\varepsilon_i}{1-h_{ii}}$. The sum of squares $\text{PRESS}=\sum_i\big(\hat\varepsilon_i/(1-h_{ii})\big)^2$ is therefore obtained **with a single fit**.
> *Proof.* We saw (1.3.4) that $\hat{\boldsymbol\beta}-\hat{\boldsymbol\beta}_{(i)}=(\mathbf X^\top\mathbf X)^{-1}\mathbf x_i\,\hat\varepsilon_i/(1-h_{ii})$. Multiply on the left by $\mathbf x_i^\top$: $\mathbf x_i^\top\hat{\boldsymbol\beta}-\mathbf x_i^\top\hat{\boldsymbol\beta}_{(i)}=h_{ii}\hat\varepsilon_i/(1-h_{ii})$. So $y_i-\mathbf x_i^\top\hat{\boldsymbol\beta}_{(i)}=\hat\varepsilon_i+h_{ii}\hat\varepsilon_i/(1-h_{ii})=\hat\varepsilon_i/(1-h_{ii})$. $\square$

A high-leverage customer is poorly predicted when left out, hence the divisor $1-h_{ii}$: the "honest" error is larger than the raw residual. An explicit loop of $n=1{,}076$ fits (one per customer left out) gives the same result as the formula: PRESS = 141.52, compared with the more optimistic residual sum of squares of 140.49.


For $K$-fold cross-validation, we write a small function (10 folds). **An important rule: use the same folds for all the models being compared** (a paired comparison). For the age + channel model, the cross-validation RMSE (root mean squared error) is 0.3629, versus 0.3613 on the training data.


### 1.4.4 Comparing several models on the survey data

Let us put the tools to the test. Here are eight candidate models, from the simplest to the most loaded:

| | Variables |
|---|---|
| **M0** | constant only |
| **M1** | age |
| **M2** | age + channel |
| **M3** | age + channel + product score |
| **M4** | M3 + service score |
| **M5** | M3 + city + welcome offer |
| **M6** | M3 + age² + age × channel interaction |
| **M7** | everything: age, age², channel, city, offer, scores, interactions |


```python
print(table[["parameters p", "adj. R²", "AIC", "BIC", "RMSE CV10"]].round(3))
```
<!--output-->
```text
       parameters p  adj. R²       AIC       BIC  RMSE CV10
model                                                      
M0                1    0.000  1082.344  1087.325      0.400
M1                2    0.065  1010.513  1020.475      0.387
M2                4    0.181   870.944   890.868      0.363
M3                5    0.251   774.786   799.691      0.348
M4                6    0.253   773.161   803.047      0.347
M5               11    0.248   785.882   840.673      0.350
M6                8    0.250   779.784   819.632      0.349
M7               15    0.248   788.987   863.702      0.351
```

Let us read this table methodically.

- The **$R^2$ and the training RMSE** improve (or stay equal) every time variables are added: they always recommend the biggest model (M7). They are not selection criteria.
- The **corrected criteria** (AIC, BIC, adjusted $R^2$, cross-validation) stop improving well before that. Remember the orders of magnitude: adding the **product score** (M2 → M3) is a huge gain, adding the **service score** (M3 → M4) is marginal, and everything that comes after (city, offer, age², interactions) brings **nothing** (or even makes things worse).
- The **BIC**, which is stricter, picks model **M3**. The other criteria (AIC, adjusted $R^2$, PRESS, cross-validation) pick **M4**, which adds the service score, but **only just**: the AIC of M4 is 1.6 points below that of M3 (a difference of less than 2: negligible, by the rule in 1.4.2), and the cross-validation RMSE goes from 0.3478 to 0.3474. So M3 and M4 predict practically equally well; at equal predictive quality, we **prefer the simpler one** (the principle of parsimony), as the BIC does. The two out-of-sample measures (PRESS and CV10) are very close to each other, which is reassuring about the reliability of the ranking.

**Nested tests** (1.2.3) answer precise questions about models where one contains the other:


The product score is highly significant ($F\approx102$); the service score is **borderline** ($F\approx3.6$, p-value of 0.058); the city and the welcome offer (p-value of 0.99), and the curvature in age and the interactions (0.80), have **no** detectable effect. This is consistent with the information criteria: *two different methods, the same conclusion*. The case of the service score illustrates the tension between AIC and BIC well: its $t$ statistic, about 1.9, is above the threshold $\sqrt2\approx1.41$ that the AIC applies implicitly (an extra parameter is kept if $t^2>2$, roughly) but not above the BIC's threshold $\sqrt{\log n}\approx2.6$ for $n\approx1000$.

### 1.4.5 Automatic selection, and why you should be wary of it

With many variables, comparing by hand becomes impossible, hence the temptation of automatic procedures: **forward** selection (start from nothing and add, at each step, the variable that improves the model most), **backward** selection, **stepwise** selection, or **all subsets**. They are convenient, but they raise a **deep statistical** problem: *the final model is chosen from the data, and then its p-values are read as if it had been chosen in advance.* The p-values and intervals of the final model are therefore **too optimistic**.

A simulation shows it. We generate $n=100$ observations of a response variable $y$ that has **no link whatsoever** with 20 explanatory variables (all pure noise). We apply forward selection by p-value (add the most significant variable as long as its p-value is below 0.05). How many "discoveries" will the method make? We repeat this 500 times.


In nearly two thirds of the datasets, the procedure "discovers" at least one explanatory variable, when there are **none** to find. The $R^2$ of the final model is clearly positive (about 0.09 on average, although the true value is 0). And in the final model, the selected coefficients **all** appear significant, which is misleading: they were kept only because they were. The "honest" procedure, which **separates** the data used to choose from the data used to test, comes back to an error rate close to the expected 5%.

> ⚠️ **The flaws of automatic selection.** (1) The **p-values and intervals** of the final model are **too optimistic** (selection bias). (2) The selected coefficients are **inflated** in absolute value (we keep those that happen to be large). (3) The result is **unstable**: another sample gives another model. (4) The procedures do not know what the variables **mean**: you may remove an essential confounder. (5) The more models you try, the more likely you are to find a "good" one by chance (this is the multiple testing problem of volume I, section 3.5.5).

> 💡 **Good practice.** (1) **Start with domain knowledge**: which variables make sense? (2) Fix the candidate models **in advance**, keep them few, and compare them by AIC/BIC and cross-validation. (3) If you must explore many variables, **set aside a test sample** *before* you start, and use it only **once**, at the end. (4) For prediction with many variables, prefer **regularization** (section 1.5), which selects more stably. (5) Describe honestly everything that was tried.

### 1.4.6 Verdict: recovering the truth

We have a luxury: the data are simulated, so we know the true model (details in the documentation of `build/shop_data2.py`). The active customers were produced by

$$\log(\text{order value})=4.00+0.008\,(\text{age}-36)+\delta_{\text{channel}}+0.12\,F_1+\varepsilon,\qquad\varepsilon\sim\mathcal N(0,\,0.35^2),$$

with $\delta=+0.22$ for the Shop, $+0.05$ for the Website and $-0.12$ for Social. Here $F_1$ is an unobserved **"taste for the products"** (mean 0, standard deviation 1); neither the city, nor the welcome offer, nor the service score **plays any part** in the order value. Let us compare with model M3, chosen by the BIC:

```text
                       estimate (M3)  95% CI low  95% CI high  truth CI contains the truth?
Intercept                     3.6543      3.5385       3.7701    NaN                      —
C(channel)[T.Website]        -0.1573     -0.2114      -0.1032 -0.170                    yes
C(channel)[T.Social]         -0.3519     -0.4045      -0.2993 -0.340                    yes
a                             0.0097      0.0078       0.0117  0.008                    yes
product_score                 0.1557      0.1255       0.1859    NaN                      —
```


The effects of the **channel** and of **age** are recovered: the 95% intervals contain the true values (−0.17 for the Website, −0.34 for Social, +0.008 per year of age). The method did discard the variables with **no real effect** (city, offer, curvature, interactions: in the "everything" model M7, their p-values range from 0.30 to 0.97). The intercept cannot be compared directly, because in M3 it corresponds to a product score of 0 (an impossible value on a scale from 1 to 5): a good example of why variables should be **centered** if we want to interpret the constant.

That leaves the case of the **service score**: it has no direct effect in the true model of the order value, and yet the AIC and cross-validation **keep** it, only just, with a $t$ statistic of about 1.9. A plausible reason is the correlation between the "product" and "service" factors in the population (a correlation of 0.3 between $F_1$ and $F_2$): since the product score measures $F_1$ imperfectly, the service score carries a little extra information about $F_1$, and therefore about the order value. It is also a reminder that **an association is not an effect**.

**One last point, about the product score.** The true effect is **0.12 per standard deviation of $F_1$**. But the estimated coefficient (about 0.16) is an effect **per rating point**, which is something else: the average rating is an **imperfect** reflection of $F_1$ (each question is noisy). The ratings were simulated (generator `build/shop_data2.py`) as

$$q_j\approx3.6+0.95\,\Big(\lambda_jF_1+\sqrt{1-\lambda_j^2}\;\eta_j\Big),\qquad\lambda_j=0.8;\ 0.7;\ 0.75;\ 0.6 .$$

A direct calculation from this formula predicts the coefficient we should expect **per rating point**:


The expected value (0.143) falls **inside** the confidence interval (0.125 to 0.186). **Reliability** (the share of the variance of the score that comes from the true factor, about 0.8) is a general notion: when an explanatory variable is measured with noise, its coefficient is **attenuated** compared with the effect of the "true" quantity (*measurement error*). Here, the change of scale (per rating point rather than per standard deviation of $F_1$) hides this effect, but it is there.

> 🧪 **One last subtlety (optional, but honest).** We observe the order value only for **active** customers (those who ordered), and in the simulation activity itself depends on $F_1$ (a taste for the products increases the number of orders). By keeping only the active customers, we make a **selection** that could slightly bias the relationship between the ratings and the order value. Here the bias is small and invisible within the intervals; but in practice, restricting a sample on a variable linked to the response is a classic source of bias. Section 2.6 (zero-inflated models) will show how to model active and inactive customers together.

> 📒 **Practice.** Workbook, chapter 1: applications 1.6 and 1.7, exercise 1.7.

> ✅ **Key takeaways (1.4).**
> - A more complex model always fits the **training** data better (increasing $R^2$) but not necessarily **new** data: this is **overfitting**.
> - **AIC** $=-2\hat\ell+2k$ aims at prediction; **BIC** $=-2\hat\ell+k\log n$ is stricter and consistent. Compare models on the same data and the same response; only the **differences** count.
> - **Cross-validation** estimates the error on new data; for linear regression, leave-one-out comes from a single fit: $\text{PRESS}=\sum_i(\hat\varepsilon_i/(1-h_{ii}))^2$.
> - **Nested $F$ tests** compare two models where one contains the other.
> - **Automatic selection** manufactures "discoveries" out of noise, inflates the coefficients and makes the p-values misleading: fix the candidate models in advance, separate choosing from testing, and explain what was tried.
> - On our data, the criteria recover the truth: age, channel and product score matter; city, welcome offer and curvature have no effect.


## 1.5 ➕ Going further: regularization (Ridge, Lasso, Elastic Net)

> 🧭 **Optional section.** It follows on directly from 1.3 (multicollinearity) and 1.4 (overfitting), and serves as a bridge to machine learning (volume III). You can skip it without losing the thread of the chapter.

> 💡 **Intuition.** When a model has many variables and little data, least squares has **too much freedom**: it uses every coefficient to hug the noise, hence huge and unstable coefficients. **Regularization** puts the coefficients on a **leash**: we minimize the error *plus* a penalty that grows with the size of the coefficients. We accept a small, deliberate bias (the coefficients are "shrunk" toward 0) in exchange for a **sharp drop in variance**. It is a direct application of the bias-variance trade-off, and proof that the Gauss-Markov theorem (1.1.5) has its limits: it says nothing about **biased** estimators.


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


The two Ridge columns coincide: `scikit-learn` does exactly the calculation in the formula. The Ridge coefficients are **shrunk** compared with least squares, modestly here ($\lambda=50$ is small compared with $n\approx1{,}000$): about 4% for age, 15% for Website, 8% for Social. The shrinkage is strongest for the channel dummies, which are **correlated with each other** (a Website customer is not a Social customer): their directions have small singular values, exactly those that the factor $d_j^2/(d_j^2+\lambda)$ penalizes most.

### 1.5.2 The Lasso: the penalty that eliminates variables

Ridge shrinks all the coefficients, but it **never sets any of them exactly to 0**. The **Lasso** (*Least Absolute Shrinkage and Selection Operator*) replaces the square with the **absolute value**:

$$\hat{\boldsymbol\beta}_{\text{lasso}}(\alpha)=\arg\min_{\boldsymbol\beta}\ \frac1{2n}\|\mathbf y-\mathbf X\boldsymbol\beta\|^2+\alpha\sum_j|\beta_j| .$$

(The $1/(2n)$ scaling is the one used by `scikit-learn`.) This seemingly tiny change has a major consequence: the Lasso produces **sparse** solutions, in which many coefficients are **exactly zero**. It is a regression that **selects** its variables while fitting them.

> 💡 **Why zeros? The geometry.** Minimizing the sum of squares under the constraint $\sum_j\beta_j^2\le r^2$ (Ridge) or $\sum_j|\beta_j|\le r$ (Lasso) gives the same result as the penalized versions. The contour lines of the sum of squares are **ellipses** centered on the least squares solution; the constrained solution is the **first point of contact** between a growing ellipse and the feasible region. For Ridge, the region is a **disk**: the contact happens at some ordinary point of a smooth curve, where no coefficient is zero. For the Lasso, the region is a **diamond** whose **corners lie on the axes**: a growing ellipse very often touches a corner, where one coefficient is exactly zero.


![The geometry of regularization. The ellipses are the contour lines of the sum of squares, centered on the least squares solution. On the left (Ridge), the feasible region is a disk and both coordinates of the contact point are nonzero. On the right (Lasso), the region is a diamond: the contact is at the corner, on the axis, with β₂ = 0 exactly.](figures/ch01-ridge-lasso-geometry.png)

**How is the Lasso computed?** It has no closed-form solution (the absolute value is not differentiable at 0), but there is a very simple algorithm: **coordinate descent**. We optimize one coefficient at a time, holding the others fixed, and start over until nothing moves. For standardized variables ($\tfrac1n\mathbf x_j^\top\mathbf x_j=1$), the update of coefficient $j$ is given by **soft thresholding**:

$$\beta_j\leftarrow S\big(\rho_j,\alpha\big),\qquad\rho_j=\frac1n\mathbf x_j^\top\big(\mathbf y-\textstyle\sum_{k\ne j}\mathbf x_k\beta_k\big),\qquad S(\rho,\alpha)=\operatorname{sign}(\rho)\,\max(|\rho|-\alpha,\,0).$$

> 📐 **Why soft thresholding?** Fix the other coefficients: we minimize over $\beta_j$ the function $\tfrac12(\beta_j-\rho_j)^2+\alpha|\beta_j|$ (by expanding and using $\tfrac1n\mathbf x_j^\top\mathbf x_j=1$). For $\beta_j>0$, the derivative is $\beta_j-\rho_j+\alpha$, which is zero at $\beta_j=\rho_j-\alpha$, valid if $\rho_j>\alpha$; the case $\beta_j<0$ is symmetric. If $|\rho_j|\le\alpha$, the right derivative at 0 ($-\rho_j+\alpha$) is $\ge0$ and the left derivative ($-\rho_j-\alpha$) is $\le0$: the minimum is exactly at **0**. The Lasso **sets to 0** any variable whose (partial) correlation with the residual is below the threshold $\alpha$, and **shrinks the others by $\alpha$**.

Written by hand, this coordinate descent gives exactly the coefficients of `scikit-learn`. With $\alpha=0.05$, we find 0.053 for age, −0.075 for Social, 0.055 for the product score, and **exactly zero** for `Website` and `service_score` (least squares gave 0.103, −0.172, 0.103, −0.075 and 0.020 respectively).


This match validates the algorithm. But look at what this arbitrarily chosen threshold $\alpha=0.05$ does: the Lasso sets to zero `service_score`, which (in the true model) has no direct effect on the order value, but also `Website`, which **does have** a real effect (about −15%, 1.2.2), and it roughly **halves** the other coefficients. This penalty is therefore **too strong**: a badly chosen $\alpha$ removes real variables and underestimates effects. Hence the importance of choosing $\alpha$ by cross-validation, which we do now.

### 1.5.3 Elastic Net: a compromise

The Lasso has a weakness: faced with a **group of highly correlated variables**, it picks one of them almost at random and eliminates the others, in an unstable way. Ridge, on the contrary, spreads the weight among them. The **Elastic Net** combines the two penalties:

$$\frac1{2n}\|\mathbf y-\mathbf X\boldsymbol\beta\|^2+\alpha\Big(\rho\sum_j|\beta_j|+\frac{1-\rho}2\sum_j\beta_j^2\Big),\qquad\rho\in[0,1].$$

For $\rho=1$ it is the Lasso; for $\rho\to0$, Ridge. It gives **sparse** solutions while remaining **stable** when variables are correlated. Both $\alpha$ and $\rho$ are chosen by cross-validation.

### 1.5.4 Many variables, few customers: the experiment

Let us put the three methods to the test (step-by-step code in the workbook, application 1.9) in a realistic **exploratory analysis** scenario: we have **35 candidate variables** to predict a customer's log order value, and only **120 customers** to train the model. Among these 35 variables, 4 carry a real signal (age, two channel dummies, the product score), a few are **plausible but useless variables** (city, welcome offer, service score, curvature in age, interactions), and **20 are pure noise** that we add ourselves (numbers drawn at random: "variables" that have nothing to do with the customers). We test on the other 956 customers of the survey.


Let us train five models: **least squares with all 35 variables**, a **benchmark** model that contains only the true variables (out of reach in practice, since we do not know which ones are true), then **Ridge**, **Lasso** and **Elastic Net** with the penalty chosen by 10-fold cross-validation on the training sample.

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


The Lasso keeps **all four true variables** (age, Website, Social, product score), with coefficients from 0.05 to 0.13 in absolute value, and lets through 7 noise variables whose coefficients are **at most 0.025**, half the smallest coefficient of a true variable: the order of magnitude helps to tell them apart. With least squares, on the other hand, the noise variables reach 0.073, a coefficient of the same order as that of the product score (0.106): the difference can no longer be seen. Notice too how far the OLS coefficients of the true variables are from those of the Lasso (age: 0.165 against 0.050). Two things add up here: the OLS coefficients are very **unstable** (age is correlated with its square, its cube and the interactions), while those of the Lasso are deliberately **pulled toward 0**.

**Regularization paths.** To see regularization at work, we plot how each coefficient changes as the penalty varies, from very strong (all the coefficients at 0) to very weak (least squares again).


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


## 1.6 ➕ Going further: robust regression

> 🧭 **Optional section.** It extends the discussion of outliers and influential observations in 1.3.4, and builds on the idea, seen in volume I (section 3.1.3), that the median is more robust than the mean.

> 💡 **Intuition.** Least squares takes the **square** of every deviation: a customer whose deviation is ten times the usual size (a misplaced decimal point in an export) weighs **a hundred times** more than an ordinary customer. A few typing errors can be enough to distort the whole model. **Robust** regression limits the influence of extreme points: it looks for the line that fits **the majority** of the data, without being pulled by a few isolated cases. It does for regression what the median does for the mean.

We go back to the clean data of the previous sections: 1,740 active customers and the model `m_clean` (`log_order ~ a + C(channel)`, with coefficients 4.221, −0.157, −0.337 and 0.0092).


### 1.6.1 The fragility of least squares

Let us return to the example of volume I (3.1.3): five orders of 20, 25, 30, 35 and 400 dollars. The **mean** (\$102) is dragged along by the last value; the **median** (\$30) does not move. We say that the median has a **breakdown point** of 50% (half the data must be corrupted to send it off to infinity), whereas that of the mean is **0%** (a single value is enough). Least squares, which generalizes the mean, inherits this fragility.

> 📐 **Why? The influence function.** An estimator $\hat\theta$ minimizes $\sum_i\rho(e_i)$. Its estimating equation is $\sum_i\psi(e_i)\,\mathbf x_i=\mathbf 0$ where $\psi=\rho'$ (like the normal equations of 1.1.3, which correspond to $\rho(e)=e^2/2$ and $\psi(e)=e$). The function $\psi$ measures the **influence** of a residual on the estimate. For least squares, $\psi(e)=e$ is **not bounded**: the more extreme a point is, the harder it pulls. A robust estimator chooses a $\rho$ whose derivative $\psi$ is **bounded**: beyond a threshold, an ever larger residual has no more influence.

### 1.6.2 M-estimators and the Huber function

The **Huber** function is quadratic for small residuals (like least squares: efficient when all is well) and **linear** for large ones (like the absolute value: the influence is capped). With a threshold $c$ (in units of the standard deviation of the residual):

$$\rho_c(u)=\begin{cases}\tfrac12u^2&\text{if }|u|\le c\\ c|u|-\tfrac12c^2&\text{if }|u|>c\end{cases}\qquad\psi_c(u)=\begin{cases}u&\text{if }|u|\le c\\ c\,\operatorname{sign}(u)&\text{if }|u|>c\end{cases}\qquad u=\frac{e}{s}$$

where $s$ is a **robust** estimate of the scale of the residuals: we use the **MAD** (median absolute deviation): $s=\operatorname{median}(|e_i-\operatorname{median}(e)|)/0.6745$ (the factor 0.6745 makes $s$ consistent with the standard deviation for normal errors). The usual threshold $c=1.345$ guarantees that, **if the errors really are normal**, the Huber estimator keeps **95% of the efficiency** of least squares: we lose very little when all is well, and gain a lot when there are outliers.

**The algorithm: iteratively reweighted least squares (IRLS).** The estimating equations $\sum_i\psi(u_i)\mathbf x_i=\mathbf 0$ can be written $\sum_iw_iu_i\mathbf x_i=\mathbf 0$ with the **weights** $w_i=\psi(u_i)/u_i$: a **weighted** regression. For Huber, $w_i=1$ if $|u_i|\le c$ and $w_i=c/|u_i|$ otherwise: the further a point is from the line, the smaller its weight. Since the weights depend on the residuals, which depend on $\boldsymbol\beta$, we **iterate**: (1) compute the residuals, (2) deduce the weights from them, (3) run a weighted regression again, until nothing moves.

Let us draw the loss and weight functions of three methods: least squares, Huber, and Tukey's "bisquare" function (more radical: very distant points get a weight of **zero**).


![Loss functions (left) and weights (right). Least squares (gray) penalizes quadratically and gives everyone the same weight. Huber (blue) becomes linear beyond 1.345 standard deviations. Tukey (orange) caps the loss and gives zero weight to very distant points.](figures/ch01-robust-functions.png)

Written by hand (workbook, application 1.10), the IRLS algorithm gives the same coefficients as the `RLM` function of `statsmodels` on the clean data, to within $10^{-4}$.


On **clean** data, Huber and least squares give almost the same coefficients (for Social: −0.333 for Huber against −0.337 for least squares). This is the 95% efficiency in action: robustness costs next to nothing. (The tiny gap, of the order of $10^{-4}$, between our version and `RLM` comes from details in how the scale is estimated.) Notice too that **18% of customers get a weight below 1 even on these clean data**: this is not a sign of trouble, it is exactly the proportion expected for normal errors, since $\mathbb P(|Z|>1.345)\approx17.9\%$. Huber does not throw away 18% of the data: it slightly reduces their weight.

### 1.6.3 A contamination: data entry errors

Now let us corrupt the data, as a badly formatted export would. For **6%** of the customers, drawn at random, the decimal point of the order value is misplaced: the value is **multiplied by 10** (\$54 becomes \$540). We keep the clean version (`df`) and make a contaminated copy (`dfc`).


With `statsmodels`, the Huber model is fitted in one line (`rlm`, for *robust linear model*); let us compare its coefficients with those of least squares on the same contaminated data:

```python
rlm_c = smf.rlm("log_order ~ a + C(channel)", data=dfc, M=sm.robust.norms.HuberT(t=1.345)).fit()
print(pd.DataFrame({"clean OLS": m_clean.params, "contaminated OLS": m_ols_c.params, "contaminated Huber": rlm_c.params}).round(3))
```
<!--output-->
```text
                       clean OLS  contaminated OLS  contaminated Huber
Intercept                  4.221             4.390               4.263
C(channel)[T.Website]     -0.157            -0.185              -0.157
C(channel)[T.Social]      -0.337            -0.392              -0.353
a                          0.009             0.009               0.009
```

The consequences for least squares are of two kinds. (1) A **bias**: the intercept is pulled upward (from 4.22 to 4.39, that is +18% on the predicted median order value: \$80.6 instead of \$68.1; on average we would expect $0.06\times\ln10\approx0.14$, and the rest comes from the way the errors happened to fall among the channels), the Website and Social effects are inflated, and the standard errors grow. (2) Above all, the **residual standard deviation** goes from 0.37 to 0.665: least squares *wrongly attributes a huge noise* to the whole model, hence confidence intervals that are far too wide, less precise forecasts, and real effects (channel, age) that become harder to detect.

Huber, for its part, **gives a low weight to the corrupted customers** (0.24 on average, against 0.97 for the intact ones). Its intercept (4.26) and its Social effect (−0.353) stay close to those of the clean data (4.22 and −0.337), whereas those of least squares drift (4.39 and −0.392). Its scale (0.40) is close to the clean standard deviation (0.37), whereas that of least squares nearly doubles (0.665). Its standard errors (0.020 for the intercept) are close to those of the clean data (0.017) and far from those of contaminated least squares (0.031).

Let us visualize this on a simple model (the log order value against age alone, so that we can draw the lines).


![Scatter plot of the log order value against age, with 6% of corrupted order values (red, about 2.3 higher). The least squares line on the contaminated data (orange) is shifted upward compared with the line on the clean data (black); the Huber line on the same contaminated data (dashed blue) stays much closer to the clean line.](figures/ch01-robust-contamination.png)

The red points form a band shifted by about $\ln10\approx2.3$ above the main cloud. The least squares line (orange) is visibly pulled upward; the Huber line (dashed blue) stays much closer to the line we would obtain without contamination (black): the intercept goes from 4.03 (clean data) to 4.17 for least squares but only to 4.07 for Huber, and the slope is almost intact (0.0092 for Huber, 0.0086 for least squares, 0.0090 without contamination). Huber is not totally insensitive (the corrupted points keep a small weight, 0.24 on average), but most of the damage is avoided.

### 1.6.4 The limit: high-leverage points

Huber's M-estimators protect against **outliers in the response** $y$ ("vertical outliers"), but **not against high-leverage points** (outliers in the *explanatory variables*, 1.3.4). Their function $\psi$ bounds the influence of the residual, but not that of the position $\mathbf x_i$: a point far away in $x$ attracts the line, and ends up with a residual that does not look large. Let us make a second contamination: this time, the **ages** are mistyped. For 1% of customers, the age is written with one digit too many (35 becomes 350).


Both methods are defeated: the age coefficient is **crushed toward 0** (by least squares and by Huber alike), because these 17 customers, supposedly up to 640 years old, have an ordinary order value: at these points, the line "age ↗, order value ↗" is contradicted, and their very high leverage gives them the power to flatten it. Estimators that are robust **to high leverage** do exist (MM-estimators, least trimmed squares), but in this case the right answer is simpler: **check the data**. An age of 350 is **impossible**: an elementary validation rule (`age <= 100`) eliminates it.

> ⚠️ **Robust does not mean infallible.** (1) A robust method does not replace **checking the data**: an age of 350 must be detected and corrected, not "absorbed" by an estimator. (2) Robust methods protect against a certain **type** of anomaly (here, errors in $y$), not against all of them. (3) They are less efficient than least squares when the data are perfectly clean (slightly: 5% for Huber). (4) Their standard errors require specific formulas; `RLM` provides them, but their properties are asymptotic. (5) If the "outliers" are **real** (a few very big customers), do not hide them: **study them**, because they may be what matters most for the business.

### 1.6.5 Another route: quantile regression

A related approach is to model not the conditional **mean** but the conditional **median**, by minimizing the **sum of the absolute values** of the residuals (loss $\rho(e)=|e|$, whose influence $\psi=\operatorname{sign}(e)$ is bounded): this is **median regression** (LAD, *least absolute deviations*), robust to vertical outliers. It generalizes to any **quantile** $\tau\in(0,1)$ with the asymmetric loss $\rho_\tau(e)=e\,(\tau-\mathbb 1_{e<0})$: we then model the $\tau$-th quantile of the response, which describes **the whole distribution** and not just its center.

Let us see it on the order values (code in the workbook, application 1.11). In the model in **dollars**, what does the Social channel do to low, middling and high order values? And in the **log** model?


![Effect of the Social channel by quantile of the order value. On the left (in dollars): the effect is small for small order values and more and more negative for large ones. On the right (in logs): the effect is roughly constant, around −0.34, with a confidence band that contains the least squares value. The blue bands are the 95% confidence intervals.](figures/ch01-quantile-regression.png)

Let us read the figure. In **dollars** (left), the effect of Social is not the same on small and large order values: the shortfall is \$13.5 for small ones (10% quantile) and \$33.9 for large ones (90% quantile), to be compared with the \$20.8 of the average effect from least squares. The mean (least squares) only sees an average effect. In **logs** (right), the effect varies little along the distribution (from −0.31 to −0.37, with confidence intervals that overlap widely and contain the least squares value, −0.337): we can regard it as **constant**. The two readings are **consistent**: a constant **multiplicative** effect ($-29\%$ of the order value, whatever its level) translates in dollars into an effect **proportional** to the level (a large order value loses more dollars than a small one). This is exactly what the simulated model was programmed to do, and it is one more reason to prefer the log: there, the effect is summed up by a **single number**.

> 📒 **Practice.** Workbook, chapter 1: applications 1.10 and 1.11, exercise 1.13.

> ✅ **Key takeaways (1.6).**
> - Least squares has a **breakdown point of 0%**: a single outlier can distort it, because its influence function $\psi(e)=e$ is not bounded.
> - **M-estimators** (Huber, Tukey) minimize $\sum\rho(e_i/s)$ with a $\rho$ of bounded influence; they are computed by **iteratively reweighted least squares** (IRLS), with a robust scale (MAD). Huber with $c=1.345$ keeps 95% efficiency if the errors are normal.
> - On our contaminated data, Huber **almost ignores** the corrupted order values; least squares is biased and believes in a huge noise.
> - M-estimators do **not** protect against **high-leverage** points: check the data first.
> - **Quantile regression** (the median or other quantiles) is robust too, and describes the effect of a variable on **the whole distribution**.


## 1.7 ➕ Going further: mixed-effects and hierarchical models

> 🧭 **Optional section.** It is for anyone who works with **grouped** data (customers within cities, pupils within classes, repeated measurements on the same people). It prepares the Bayesian hierarchical models of chapter 6.

> 💡 **Intuition.** Ordinary regression assumes that the observations are **independent** (assumption H4 of 1.1.2). But the 20 orders collected at the **same pickup point** resemble one another: they share the same staff, the same location, the same atmosphere. Treating them as 20 independent observations amounts to counting twenty times a piece of information that exists only once: we believe we are more certain than we are. The **mixed model** explicitly recognizes that each group has its own "personality" (its own baseline level) and models it as a **random effect**, drawn from a common distribution. Each group is thus both **different** from the others and **linked** to them.

### 1.7.1 A grouped dataset: the pickup points

The shop delivers in part through **30 pickup points** (partner stores where customers come to collect their parcels). For each order collected, we have the **delivery time** (from 1 to 10 days) and the **satisfaction rating** (out of 20). The pickup points have very uneven sizes (some received 4 orders, others nearly 60), and some are in an **urban** area. The data are simulated (fixed seed) from a model that we know, as usual:

$$\text{rating}_{ij}=12+1.2\,\text{urban}_j+u_{0j}+(-0.7+u_{1j})(\text{days}_{ij}-5)+\varepsilon_{ij},$$

where $i$ numbers the orders of pickup point $j$, $u_{0j}\sim\mathcal N(0,1.6^2)$ is the **pickup point's own baseline level** ("some pickup points get more generous ratings"), $u_{1j}\sim\mathcal N(0,0.3^2)$ is that pickup point's **own sensitivity to delay**, and $\varepsilon_{ij}\sim\mathcal N(0,1.8^2)$ is the noise.


One important fact already. The 30 baseline levels $u_{0j}$ were **drawn** from a distribution with standard deviation 1.6, but with only 30 pickup points, their **realized** standard deviation is only 1.31. With few groups, the variance components are **poorly known**: we will come back to this.

### 1.7.2 Three ways to treat the groups

To estimate the baseline level of each pickup point, three strategies are open to us:

1. **Complete pooling**: we ignore the groups (ordinary regression on the 484 orders). We assume that all the pickup points are identical.
2. **No pooling**: we estimate each pickup point **separately** (one dummy per pickup point). We assume that they have nothing in common.
3. **Partial pooling**: the **mixed model**. Each pickup point has its own level, but these levels are assumed to be drawn from the same distribution: the information from one pickup point **helps** to estimate the others.

Let us start with the first two, and look at the consequences for the standard errors. Ordinary regression (groups ignored) gives a delivery time coefficient of −0.721 (standard error 0.039) and an "urban" effect of 0.482, with a standard error of 0.224 (interval from 0.04 to 0.92). With one dummy per pickup point, the delivery time coefficient is −0.703 (standard error 0.034), but the "urban" effect can no longer be estimated (it is confounded with the pickup point dummies).


> ⚠️ **The problem with complete pooling.** The p-values and intervals of this first model assume 484 **independent** observations. But they are grouped into 30 pickup points. For a variable that only varies **between** pickup points (such as `urban`), the information comes from only 30 units, not 484: complete pooling **severely underestimates** its uncertainty. We demonstrate this by simulation below (1.7.6).

**No pooling** has the opposite drawback: it cannot estimate the effect of a group-level variable (`urban`), and it estimates the level of a small pickup point (4 orders) very badly: the estimate is too noisy.

### 1.7.3 The random-intercept model

The **random-intercept mixed model** is written

$$y_{ij}=\mathbf x_{ij}^\top\boldsymbol\beta+u_{j}+\varepsilon_{ij},\qquad u_j\sim\mathcal N(0,\tau^2),\quad\varepsilon_{ij}\sim\mathcal N(0,\sigma^2),$$

where the $u_j$ and the $\varepsilon_{ij}$ are independent. The $\boldsymbol\beta$ are the **fixed effects** (common to all), the $u_j$ are **random effects**. There are two variance parameters: $\tau^2$ (variance **between** pickup points) and $\sigma^2$ (variance **within** a pickup point).

> 📐 **What this implies for the observations.** For two orders $i\ne i'$ from the **same** pickup point, $\operatorname{Cov}(y_{ij},y_{i'j})=\operatorname{Var}(u_j)=\tau^2$: they are **correlated**, with a correlation
> $$\rho=\frac{\tau^2}{\tau^2+\sigma^2}\qquad\text{(intraclass correlation coefficient, ICC).}$$
> For two orders from different pickup points, the covariance is zero. The vector of the $n_j$ orders of a pickup point therefore has the covariance matrix $\mathbf V_j=\sigma^2\mathbf I+\tau^2\mathbf 1\mathbf 1^\top$ ("compound symmetry"). Consequently, the **variance of the mean** of $n_j$ orders is $\tau^2+\sigma^2/n_j$, not $\sigma^2/n_j$: *there is a floor*, $\tau^2$, below which we can never go by adding orders within the same pickup point. The **effective sample size** of a group of $m$ orders is $m/(1+(m-1)\rho)$ (the denominator is the "design effect").

**The ICC answers the question "do the groups matter?".** Let us compare two situations. First, a case where the answer is **no**: the shop's customers live in six **cities**. Does the order value depend on the city, beyond age and channel?


The ICC is estimated at **0** (the between-city variance is estimated on the boundary of the parameter space: exactly 0): once age and channel are taken into account, the city explains nothing about the order value. The mixed model would have been superfluous here, and our analyses in the previous sections (with no city effect) were legitimate. Remember that **grouping does not always imply dependence**: the mixed model is a tool to use when the ICC is substantial.

For the pickup points, the situation is quite different. A random-intercept mixed model is fitted in one line with `statsmodels` (`groups` names the grouping variable):

```python
m_ri = smf.mixedlm("rating ~ dc + urban", rel, groups=rel["pickup_point"]).fit(reml=True)
print(m_ri.summary().tables[1])
```
<!--output-->
```text
            Coef. Std.Err.        z  P>|z|  [0.025  0.975]
Intercept  12.489    0.364   34.284  0.000  11.775  13.202
dc         -0.710    0.034  -21.047  0.000  -0.776  -0.644
urban       0.377    0.534    0.705  0.481  -0.671   1.424
Group Var   1.711    0.280                                
```


The `Group Var` line gives $\hat\tau^2=1.711$; with a residual variance $\hat\sigma^2=4.350$, the ICC is $1.711/(1.711+4.350)\approx0.282$. More than a quarter (28%) of the residual variance of the ratings lies **between pickup points**: two orders from the same pickup point are correlated (correlation ≈ 0.28). With 16 orders per pickup point on average, the **design effect** is considerable: $1+(m-1)\rho\approx1+15\times0.28\approx5.2$. For a variable that only varies between pickup points, the 484 orders **are worth about 484/5.2 ≈ 93 independent observations**.

Look at the result for `urban`: its standard error is 0.534 with the mixed model, against 0.224 for the ordinary regression of 1.7.2, that is **2.4 times more**. The ordinary confidence interval (from 0.04 to 0.92) **excludes** zero and suggests a "significant" effect; the mixed one (from −0.67 to 1.42) **does not exclude it**. This is the design effect in action: about the type of pickup point, the 484 orders only carry the information of 30 pickup points.

**How is this model estimated? The REML method.** The variance of $\hat{\boldsymbol\beta}$ depends on $\mathbf V=\operatorname{diag}(\mathbf V_j)$, which depends on $\tau^2$ and $\sigma^2$, both unknown. Given $\mathbf V$, the estimator of the fixed effects is that of **generalized least squares** (which weights each observation according to its reliability)

$$\hat{\boldsymbol\beta}=\big(\mathbf X^\top\mathbf V^{-1}\mathbf X\big)^{-1}\mathbf X^\top\mathbf V^{-1}\mathbf y .$$

The variance parameters are estimated by maximum likelihood, but the "classical" version **underestimates** the variances (like dividing by $n$ instead of $n-p$, 1.1.5): the **restricted likelihood (REML)** is preferred. It maximizes the likelihood of the **residuals** (the combinations of the data that do not depend on the fixed effects) and corrects this bias. `statsmodels` (`reml=True`, the default) and R (`lme4`) use REML.

### 1.7.4 Partial pooling: shrinkage

The great appeal of the mixed model is what it does with the **group levels**. Once the fixed effects are estimated, we predict the random effect $u_j$ of each pickup point with the **best linear unbiased predictor (BLUP)**.

> 📐 **The BLUP is a shrunken mean.** Let $\bar r_j$ be the mean, for pickup point $j$, of the "fixed" residuals $r_{ij}=y_{ij}-\mathbf x_{ij}^\top\hat{\boldsymbol\beta}$ (this is the "no pooling" estimate of the pickup point's baseline level). The BLUP is
> $$\hat u_j=\underbrace{\frac{\tau^2}{\tau^2+\sigma^2/n_j}}_{B_j\in(0,1)}\ \bar r_j .$$
> *Proof.* For a group of $n_j$ observations, $\mathbf V_j=\sigma^2\mathbf I+\tau^2\mathbf 1\mathbf 1^\top$ satisfies $\mathbf V_j\mathbf 1=(\sigma^2+n_j\tau^2)\mathbf 1$, so $\mathbf V_j^{-1}\mathbf 1=\mathbf 1/(\sigma^2+n_j\tau^2)$. The BLUP is $\hat u_j=\tau^2\,\mathbf 1^\top\mathbf V_j^{-1}\mathbf r_j=\tau^2\,\dfrac{n_j\bar r_j}{\sigma^2+n_j\tau^2}=\dfrac{\tau^2}{\tau^2+\sigma^2/n_j}\,\bar r_j$. $\square$
>
> The factor $B_j$ is the **reliability** of the group mean. For a **large** group ($n_j\to\infty$), $B_j\to1$: we trust its mean. For a **small** group, $B_j$ is small: its mean is noisy, and we **pull it toward the overall mean** (0). It is a compromise between "this pickup point is unique" ($B_j=1$, no pooling) and "all pickup points are alike" ($B_j=0$, complete pooling).

The formula reproduces exactly the predictions of `statsmodels`. Let us now compare the two estimates with the **truth**, which we know here (the true $u_{0j}$): the root mean squared error (RMSE) is 0.900 with no pooling and 0.765 with partial pooling; for the ten pickup points with 8 orders or fewer, 1.273 against 1.031.


The error with respect to the **true** levels is therefore lower with partial pooling, and the gain is **clearest for the small pickup points**, whose individual estimates were the noisiest. Let us see the mechanism on a plot: for each pickup point (sorted by size), we link its "no pooling" estimate to its shrunken estimate.


![Baseline level of each of the 30 pickup points, sorted by number of orders. The orange circles are the means of each pickup point, the blue dots their versions shrunken by the mixed model, the black dashes the truth. The gray segments link the two estimates. The shrinkage is strong for small pickup points (left) and weak for large ones (right).](figures/ch01-shrinkage.png)

The picture tells the central idea. On the left, the **small** pickup points (4 to 8 orders): their raw mean (orange circle) is highly variable, sometimes extreme; the model **pulls it clearly toward 0** (blue dot), which often brings it closer to the truth (black dash). On the right, the **large** pickup points: the raw estimate is already reliable and the shrinkage is weak. This principle, **"borrowing strength from the other groups"**, is one of the most powerful in modern statistics: we will meet it again in the Bayesian framework (chapter 6, with the *prior* $u_j\sim\mathcal N(0,\tau^2)$).

### 1.7.5 Random slopes: each pickup point has its own sensitivity to delay

So far, all the pickup points share the same slope (−0.7 point per extra day, on average). But the real data were produced with a **slope specific to each pickup point** ($u_{1j}$). We include it as a **random slope**: $y_{ij}=\beta_0+\beta_1x_{ij}+\dots+u_{0j}+u_{1j}x_{ij}+\varepsilon_{ij}$, where the pair $(u_{0j},u_{1j})$ is drawn from a bivariate normal distribution with covariance matrix $\mathbf G$.


The variance components are reasonably close to the true values, given the small number of pickup points: the standard deviation of the baseline levels is estimated at 1.19 (true: 1.6, but **realized**: 1.31, so the estimate matches what was actually drawn), that of the slopes at 0.28 (true: 0.3), the residual standard deviation at 1.93 (true: 1.8). The estimated level/slope correlation (0.21), when the true one is zero, is sampling noise (its error is large with 30 pickup points). Among the **fixed effects**, delivery time is well recovered: −0.76 point per day (true: −0.7, interval [−0.89, −0.63]). The "urban" effect, on the other hand, is estimated at 0.28 with a standard error of 0.50: **positive but very imprecise** (the true value, 1.2, is less than two standard errors away). With 30 pickup points, a group-level effect of this size simply cannot be measured precisely.

**Comparing the two models with a likelihood ratio test.** The model with a random intercept alone and the model with a random intercept and slope are nested. We compare their likelihoods. Since the two models have the **same fixed effects**, REML would also do; the cautious practice, which we follow, is to compare models fitted by **maximum likelihood** (ML), because REML likelihoods cannot be compared between models with different fixed effects.


We find log-likelihoods of −1,067.99 (random intercept) and −1,047.41 (random intercept and slope), hence $\text{LR}=41.15$ and a p-value of $6.5\times10^{-10}$ ($\chi^2$ mixture): the random slope is very clearly justified; the AIC (2,108.8 against 2,146.0) reaches the same conclusion.

> ⚠️ **An optimization pitfall.** While we were preparing this block, the same line fitted with `method="lbfgs"` (the optimizer we had used for the random slope) returned an **infinite** log-likelihood for the random-intercept model, without the slightest error: the optimizer had converged to a degenerate solution (between-group variance equal to 0). With the default optimizer, or with `bfgs`, we get −1,067.99, the value that `lme4` also gives. **An optimizer can fail silently.** Always check that a fit is plausible (finite log-likelihood, reasonable variances) and, when in doubt, compare two optimizers or the result of `lme4`.

> ⚠️ **A testing pitfall.** Testing that a **variance** is zero ($H_0:\tau_1^2=0$) puts the null hypothesis **on the boundary** of the parameter space (a variance is $\ge0$): the distribution of the likelihood ratio is not a plain $\chi^2$ but a **mixture** of $\chi^2$ (here 50/50 between $\chi^2_1$ and $\chi^2_2$). Using a naive $\chi^2_2$ is **conservative** (p-value too large).

Let us now visualize the result: the lines of **each pickup point** (predicted with their random effects), around the average line.


![Regression lines specific to each pickup point (orange: urban, green: non-urban) around the average effect (black). The pickup points differ in their baseline level (vertical shift) and in their sensitivity to delay (slope).](figures/ch01-lines-by-pickup-point.png)

**The same results in R with `lme4`.** The `lme4` package is the reference for these models. An R block (visible in the chapter's source files) reads the file `data/ch01-pickup-points.csv` again and fits the same model; it gives exactly the same numbers as `statsmodels`: fixed effects 12.596, −0.760 and 0.277, standard deviations 1.195 (baseline level) and 0.281 (slope), correlation 0.21 and residual standard deviation 1.930.


### 1.7.6 Why ignoring the groups is dangerous: a simulation

Let us finish with the promised demonstration: what ignoring the group structure does to the reliability of the tests. We take the **same** pickup point sizes and the same variance between pickup points, but suppose that the type of pickup point (urban or not) has **no real effect**. A good test should then reject the hypothesis "no effect" in **5%** of cases. How often do the two methods actually reject it? We repeat 300 times.


Ordinary regression, which ignores the grouping, declares a "significant" effect in **more than half** of the simulations (55.3%) although there is **no effect**: more than ten times the nominal rate of 5%. This is the direct consequence of the design effect: a **flood of false positives**. The mixed model stays close to the nominal level (6.7%, slightly above 5%, as expected: the Wald approximation is a little optimistic with only 30 groups); its $z$ statistic has a standard deviation close to 1, and its variance between pickup points is estimated without noticeable bias. This is why, as soon as the data are grouped, **ordinary standard errors cannot be trusted for group-level variables**.

The same simulation confirms the warning of 1.7.5: with the `lbfgs` optimizer, most fits of this rather simple model degenerate (43 out of 60: the variance between pickup points is estimated at 0, which distorts everything), whereas the default optimizer never does (0 out of 60). A result that looks plausible can be wrong: this is why we compared our results with those of `lme4`.

> ⚠️ **Precautions.**
> - **Few groups** (fewer than 5 to 10): the between-group variances are very poorly estimated, and the Wald approximations for the fixed effects are too optimistic. In that case, consider treating the group as a **fixed** effect (one dummy per group), or a Bayesian approach.
> - **Fixed or random effects?** Treating the groups as **random** makes sense if we want to generalize to other groups of the same population (the 30 pickup points are a sample of the possible pickup points) and if the groups are numerous. If the groups are **all** those that exist (the 6 cities) and few in number, fixed effects are enough.
> - **Convergence**: the optimization of these models is sometimes delicate (variances close to 0, correlations close to ±1). Try another optimizer (`method="bfgs"`, `"powell"`…), simplify the random structure, or compare with `lme4`.
> - **Interpretation**: the fixed effects are **average** effects in the population of groups; the random effects are **deviations** specific to each group.

> 📒 **Practice.** Workbook, chapter 1: application 1.12, exercise 1.12.

> ✅ **Key takeaways (1.7).**
> - **Grouped** observations (customers in the same city, orders from the same pickup point) are not always independent; ignoring this makes the **standard errors too small**, especially for group-level variables.
> - The **mixed model** adds **random effects**: $y_{ij}=\mathbf x_{ij}^\top\boldsymbol\beta+u_j+\varepsilon_{ij}$, $u_j\sim\mathcal N(0,\tau^2)$. The **ICC** $=\tau^2/(\tau^2+\sigma^2)$ measures the share of variance due to the groups (it was zero for the cities, substantial for the pickup points).
> - The random effects are predicted by **shrinkage**: $\hat u_j=\frac{\tau^2}{\tau^2+\sigma^2/n_j}\bar r_j$. Small groups are pulled more strongly toward the mean: this is **partial pooling**, which beats both "all the same" and "all different".
> - **Random slopes** can be added. Models are compared with a likelihood ratio test (**beware** of the limiting distribution on the boundary of the parameter space); estimation is done by **REML**.
> - `statsmodels.MixedLM` and `lme4` in R give the same results.


## Chapter 1 summary

You now know how to:

- **write and solve** a linear model $\mathbf y=\mathbf X\boldsymbol\beta+\boldsymbol\varepsilon$ with the normal equations, understand why the solution is an **orthogonal projection**, and prove the **Gauss-Markov** theorem;
- **interpret** the coefficients (categorical variables through dummies, "all else being equal", models in logarithms, back-transformation to predict a mean);
- **do inference**: standard errors, $t$ tests and $F$ tests of nested models, confidence and **prediction** intervals, pairs bootstrap, knowing under which assumptions they are valid;
- **make a diagnosis**: residual plots, Breusch-Pagan and Durbin-Watson tests, **leverage** and **Cook's distance**, **VIF**, robust standard errors, and remedy the defects (transform, center, change the model);
- **choose a model** without cheating: AIC, BIC, cross-validation (PRESS), nested tests, and be wary of automatic selection;
- (optionally) **regularize** (Ridge, Lasso, Elastic Net) when there are many variables, **resist** outliers (Huber, quantile regression) and **model grouped data** (mixed effects, shrinkage).

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.12 and exercises 1.1 to 1.13 (with solutions) cover, in the order of the chapter, everything there is to practice.

Chapter 2 generalizes regression to responses that are **neither continuous nor normal**: does a customer repurchase (yes/no)? How many orders do they place (a whole number)? This is the setting of **generalized linear models**, of which the linear regression of this chapter is the simplest special case.
