## 1.4 The notation sheet

> 💡 **What is this sheet for?** Data science books are full of symbols. The goal is not to learn them by heart, but to **know where to look** when one of them stops you. Keep this page open while reading all the volumes.

### 1.4.1 Typographic conventions

| What you see | What it means | Example |
|---|---|---|
| Italic lowercase letter: $x$, $a$, $\eta$ | a **number** (scalar) | $x = 3.5$ |
| Bold lowercase: $\mathbf{x}$, $\mathbf{y}$, $\boldsymbol{\theta}$ | a **vector** (a column by default) | $\mathbf{x} = (1, 2, 3)^\top$ |
| Bold uppercase: $\mathbf{A}$, $\mathbf{X}$ | a **matrix** | $\mathbf{X} \in \mathbb{R}^{n\times p}$ |
| Italic uppercase: $X$, $Y$ | (in chapter 2) a **random variable** | $X$ = amount of a basket |
| Hat: $\hat{y}$, $\hat{\theta}$ | an **estimated** or **predicted** value | $\hat{y}_i$ = prediction for $i$ |
| Bar: $\bar{x}$ | the **mean** | $\bar{x} = \frac1n\sum x_i$ |
| Star: $p^\star$, $\theta^\star$ | the **optimal** value | $p^\star = 34.09$ |
| Superscript $\top$: $\mathbf{A}^\top$ | the **transpose** (rows ↔ columns) | |
| Superscript $-1$: $\mathbf{A}^{-1}$ | the **inverse** of a matrix | $\mathbf{A}\mathbf{A}^{-1} = \mathbf{I}$ |

> ⚠️ **Watch the indices.** $x_i$ is the $i$-th **element** of a vector, or the $i$-th **observation**. $x_{ij}$ is the element in row $i$, column $j$ of a matrix. In mathematics we count from **1**; in Python, from **0**: $x_1$ is written `x[0]`. This is the number one source of errors when turning a formula into code.

### 1.4.2 Sets and logic

| Symbol | Read as | Example and meaning |
|---|---|---|
| $\mathbb{N}, \mathbb{Z}, \mathbb{Q}, \mathbb{R}$ | natural numbers, integers, rationals, reals | $\mathbb{R}$ = every number on the line |
| $\mathbb{R}^n$ | vectors of $n$ real numbers | $\mathbb{R}^3$: ordinary space |
| $\mathbb{R}^{n\times p}$ | matrices with $n$ rows and $p$ columns | a data table |
| $\in$ | "belongs to" | $3 \in \mathbb{N}$ |
| $\subset$ | "is included in" | $\mathbb{N} \subset \mathbb{R}$ |
| $\cup$, $\cap$ | union, intersection | $A \cup B$: in $A$ **or** $B$ |
| $\emptyset$ | empty set | |
| $\forall$ | "for all" | $\forall x \in \mathbb{R},\; x^2 \ge 0$ |
| $\exists$ | "there exists" | $\exists x,\; x^2 = 2$ |
| $\Rightarrow$ | "implies" | $x > 2 \Rightarrow x > 1$ |
| $\Leftrightarrow$ | "if and only if" | |
| $:=$ | "is defined as" | $f(x) := x^2$ |
| $\approx$, $\propto$ | approximately equal; proportional to | |

### 1.4.3 Sums, products, functions

| Symbol | Meaning | NumPy equivalent |
|---|---|---|
| $\sum_{i=1}^n x_i$ | $x_1 + x_2 + \dots + x_n$ | `x.sum()` |
| $\prod_{i=1}^n x_i$ | $x_1 \times x_2 \times \dots \times x_n$ | `x.prod()` |
| $\bar{x} = \frac1n\sum x_i$ | mean | `x.mean()` |
| $\max$, $\min$ | largest, smallest value | `x.max()`, `x.min()` |
| $\arg\min_\theta f(\theta)$ | **the argument** $\theta$ that makes $f$ smallest | `np.argmin(f_values)` |
| $\arg\max$ | the same for the maximum | `np.argmax` |
| $\lvert x\rvert$ | absolute value | `np.abs(x)` |
| $\lfloor x\rfloor$, $\lceil x\rceil$ | rounded down, rounded up | `np.floor`, `np.ceil` |
| $\exp(x) = e^x$, $\ln x$ | exponential, natural logarithm | `np.exp`, `np.log` |
| $\mathbb{1}[\text{cond}]$ | 1 if the condition is true, 0 otherwise | `(cond).astype(int)` |
| $f: A\to B$ | $f$ takes values in $A$ to values in $B$ | |
| $f\circ g$ | composition: $(f\circ g)(x) = f(g(x))$ | |
| $\lim_{x\to a} f(x)$ | limit | |
| $\binom{n}{k}$ | "$n$ choose $k$" | `math.comb(n, k)` |
| $n!$ | factorial | `math.factorial(n)` |

### 1.4.4 Linear algebra and calculus

| Symbol | Meaning | NumPy equivalent |
|---|---|---|
| $\mathbf{u}\cdot\mathbf{v} = \mathbf{u}^\top\mathbf{v}$ | dot product | `u @ v` |
| $\lVert\mathbf{v}\rVert$ or $\lVert\mathbf{v}\rVert_2$ | Euclidean norm $\sqrt{\sum v_i^2}$ | `np.linalg.norm(v)` |
| $\lVert\mathbf{v}\rVert_1$ | 1-norm: $\sum\lvert v_i\rvert$ | `np.linalg.norm(v, 1)` |
| $\mathbf{A}\mathbf{B}$ | matrix product | `A @ B` |
| $\mathbf{A}^\top$ | transpose | `A.T` |
| $\mathbf{A}^{-1}$ | inverse | `np.linalg.inv(A)` (or better: `solve`) |
| $\mathbf{I}$ | identity matrix | `np.eye(n)` |
| $\det\mathbf{A}$ | determinant | `np.linalg.det(A)` |
| $\operatorname{rank}\mathbf{A}$ | number of independent columns | `np.linalg.matrix_rank(A)` |
| $\operatorname{tr}\mathbf{A}$ | trace (sum of the diagonal) | `np.trace(A)` |
| $\lambda$, $\mathbf{v}$ | eigenvalue, eigenvector: $\mathbf{A}\mathbf{v} = \lambda\mathbf{v}$ | `np.linalg.eig(A)` |
| $\mathbf{A} = \mathbf{U}\boldsymbol{\Sigma}\mathbf{V}^\top$ | singular value decomposition | `np.linalg.svd(A)` |
| $f'(x)$ or $\dfrac{df}{dx}$ | derivative | |
| $\dfrac{\partial f}{\partial x_j}$ | partial derivative | |
| $\nabla f$ | gradient (vector of partial derivatives) | |
| $\nabla^2 f$ or $\mathbf{H}$ | Hessian (matrix of second derivatives) | |
| $\int_a^b f(x)\,dx$ | integral (area under the curve) | `scipy.integrate.quad` |

### 1.4.5 The Greek alphabet in data science

Greek letters turn up everywhere. Here are the ones you will meet, with their **usual** meaning (not an absolute rule).

| Letter | Name | Common use |
|---|---|---|
| $\alpha$ | alpha | significance level of a test; intercept; regularization parameter |
| $\beta$ | beta | regression coefficients |
| $\gamma$ | gamma | learning rate (sometimes); Gamma function |
| $\delta$, $\Delta$ | delta | a small change; $\Delta x$ = difference |
| $\varepsilon$ | epsilon | a very small quantity; a model's **error** (noise) |
| $\eta$ | eta | **learning rate** |
| $\theta$ | theta | a model's **parameters** (what we learn) |
| $\lambda$ | lambda | eigenvalue; Lagrange multiplier; rate of an exponential distribution; regularization strength |
| $\mu$ | mu | **mean** of a distribution (theoretical) |
| $\nu$ | nu | degrees of freedom |
| $\pi$ | pi | 3.14159…; or a probability |
| $\rho$ | rho | **correlation** coefficient |
| $\sigma$, $\Sigma$ | sigma | **standard deviation** ($\sigma$); covariance matrix ($\boldsymbol\Sigma$); ⚠️ $\sum$ is the summation sign, not the same symbol |
| $\tau$ | tau | a threshold |
| $\phi$, $\varphi$ | phi | density of the normal distribution ($\varphi$); a transformation function |
| $\Phi$ | capital phi | cumulative distribution function of the normal distribution |
| $\chi^2$ | chi-squared | chi-squared distribution and test |
| $\omega$, $\Omega$ | omega | the set of possible outcomes ($\Omega$) |

> 🧪 **A trick for reading an unfamiliar formula.** (1) First spot what is a number, a vector, a matrix (the typography tells you). (2) Look for what is being *summed* or *minimized*. (3) Replace the symbols with a tiny numerical example ($n = 3$). A formula almost always becomes clear on a three-element example.

### 1.4.6 Example: reading a formula from start to finish

Here is the least-squares loss function, which you now know:

$$\hat{\boldsymbol\theta} = \arg\min_{\boldsymbol\theta}\; \sum_{i=1}^{n}\bigl(y_i - \mathbf{x}_i^\top\boldsymbol\theta\bigr)^2 .$$

Word for word: "the estimated parameter vector $\hat{\boldsymbol\theta}$ is **the argument $\boldsymbol\theta$ that minimizes** the sum, over the $n$ observations, of the **squared difference** between the observed value $y_i$ and the prediction $\mathbf{x}_i^\top\boldsymbol\theta$." On our three points $(1,2)$, $(2,3)$, $(3,5)$ (section 1.3), this formula gives $\hat{\boldsymbol\theta} = (1.5,\;1/3)$ and a sum of squares of $1/6 \approx 0.1667$.

```python hide
import numpy as np
x = np.array([1.0, 2.0, 3.0]); y = np.array([2.0, 3.0, 5.0])
X = np.column_stack([x, np.ones_like(x)])
theta_hat = np.linalg.solve(X.T @ X, X.T @ y)
print("theta hat =", theta_hat.round(4))
print("sum of squares =", round(((y - X @ theta_hat) ** 2).sum(), 4))
```
<!--output-->
```text
theta hat = [1.5    0.3333]
sum of squares = 0.1667
```

A formula, a sentence, a numerical example: this triple reading is what will make you self-sufficient.
