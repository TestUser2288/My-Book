# Chapter 1: Mathematics for Data Science — exercises and applications

> 🧭 This workbook chapter goes with chapter 1 of the book. You will handle vectors, matrices, derivatives, gradients and optimization on the shop's small examples. No external data: everything is defined in the text. Prerequisite: chapter 1 of the book. The code is written in Python with NumPy and SciPy; each application moves forward in small steps, with the result below each block.

## Setup

Once only, at the start of the session:

```python
import math
import numpy as np
```

## Applications

### Application 1.1 — Redundant columns: the rank of a table

*Section 1.1.2 of the book.*

**Context.** A product file contains the price before tax *and* the price with tax, equal to 1.19 times the price before tax. Is one of the two columns useless?

**Step 1: build the table and measure its rank.** The rank is the number of truly independent columns.

```python
before_tax = np.array([40.0, 25.0, 60.0, 15.0])
table = np.column_stack([before_tax, 1.19 * before_tax])        # two columns: before tax and with tax
print("columns:", table.shape[1], "  rank:", np.linalg.matrix_rank(table))
```
<!--output-->
```text
columns: 2   rank: 1
```

The rank is 1: the with-tax column says nothing more than the before-tax column.

**Step 2: add real information.** Let us add the weight of each product (in kg), which has nothing to do with the price.

```python
weight = np.array([1.2, 0.4, 2.5, 0.3])
table3 = np.column_stack([before_tax, 1.19 * before_tax, weight])
print("columns:", table3.shape[1], "  rank:", np.linalg.matrix_rank(table3))
```
<!--output-->
```text
columns: 3   rank: 2
```

Three columns, but the rank only rises to 2: the before-tax/with-tax redundancy is still there.

**Step 3: see the consequence.** A regression solves a system with the matrix $\mathbf{X}^\top\mathbf{X}$. For a table whose rank is too low, that matrix is singular:

```python
G = table.T @ table
print("determinant of X^T X:", round(np.linalg.det(G), 6))
print("eigenvalues         :", np.linalg.eigvalsh(G).round(4))
```
<!--output-->
```text
determinant of X^T X: 0.0
eigenvalues         : [   -0.    14617.405]
```

The determinant is (numerically) zero and one eigenvalue is zero: the system has no unique solution, and we cannot tell the roles of the two prices apart. This is **multicollinearity**.

> **Going further.** Remove the with-tax column and recompute the determinant of $\mathbf{X}^\top\mathbf{X}$ for the table (before tax, weight). What do you notice?

### Application 1.2 — The matrix of similarities between customers

*Section 1.1.2 of the book.*

**Context.** Five customers are described by their purchases in three categories (pottery, textiles, jewelry). We want to compare **all** the customers in pairs in one go.

**Step 1: the profile matrix.** One row per customer.

```python
customers = {"Alice": [3, 1, 0], "Ben": [6, 2, 0], "Carla": [0, 1, 4],
             "Diana": [1, 0, 5], "Eden": [2, 2, 2]}
names = list(customers)
X = np.array(list(customers.values()), dtype=float)
print(X)
```
<!--output-->
```text
[[3. 1. 0.]
 [6. 2. 0.]
 [0. 1. 4.]
 [1. 0. 5.]
 [2. 2. 2.]]
```

**Step 2: normalize the rows.** Each row is divided by its norm, so that its length is 1.

```python
U = X / np.linalg.norm(X, axis=1, keepdims=True)
print("norms of the rows of U:", np.linalg.norm(U, axis=1).round(3))
```
<!--output-->
```text
norms of the rows of U: [1. 1. 1. 1. 1.]
```

**Step 3: all the similarities at once.** The product $\mathbf{U}\mathbf{U}^\top$ gathers the cosines.

```python
S = U @ U.T
print(" " * 8 + "".join(f"{n:>8}" for n in names))
for i, n in enumerate(names):
    print(f"{n:<8}" + "".join(f"{S[i, j]:8.2f}" for j in range(len(names))))
```
<!--output-->
```text
           Alice     Ben   Carla   Diana    Eden
Alice       1.00    1.00    0.08    0.19    0.73
Ben         1.00    1.00    0.08    0.19    0.73
Carla       0.08    0.08    1.00    0.95    0.70
Diana       0.19    0.19    0.95    1.00    0.68
Eden        0.73    0.73    0.70    0.68    1.00
```

**Reading the result.** The diagonal is 1 (everyone resembles themselves perfectly) and the matrix is symmetric. Alice and Ben score 1.00: the same profile, simply with more volume. Carla and Diana, who both love jewelry, are very close. Eden, who buys a bit of everything, is moderately close to everyone (between 0.68 and 0.73) without having a "twin".

**Step 4: everyone's nearest neighbor.** To recommend products, we look at what the most similar customer buys. We ignore the diagonal (resemblance to oneself) before looking for the maximum.

```python
S2 = S.copy()
np.fill_diagonal(S2, -1)
for i, n in enumerate(names):
    j = S2[i].argmax()
    print(f"nearest neighbor of {n:<5} : {names[j]:<5} (similarity {S2[i, j]:.2f})")
```
<!--output-->
```text
nearest neighbor of Alice : Ben   (similarity 1.00)
nearest neighbor of Ben   : Alice (similarity 1.00)
nearest neighbor of Carla : Diana (similarity 0.95)
nearest neighbor of Diana : Carla (similarity 0.95)
nearest neighbor of Eden  : Alice (similarity 0.73)
```

With five thousand customers, the code would be exactly the same.

> **Going further.** Replace cosine similarity with Euclidean distance: do the nearest neighbors change? Why (reread section 1.1.1 on cosine and distance)?

### Application 1.3 — The main direction of a cloud of customers

*Section 1.1.3 of the book.*

**Context.** For 200 customers, we measure the number of monthly visits to the site and their monthly spending. The two seem to be related. Which axis best summarizes the cloud?

**Step 1: simulate the data** (with a fixed seed, so you get the same numbers).

```python
rng = np.random.default_rng(42)
n = 200
visits = rng.normal(6, 2, n)                         # visits per month
spending = 15 * visits + rng.normal(0, 12, n)        # spending in dollars, linked to visits
```

**Step 2: standardize** (mean 0, standard deviation 1), so that both variables are on the same scale.

```python
def standardize(x):
    return (x - x.mean()) / x.std(ddof=1)

Z = np.column_stack([standardize(visits), standardize(spending)])
C = np.cov(Z.T)                                      # 2 x 2 covariance matrix
print("Covariance matrix:\n", C.round(3))
```
<!--output-->
```text
Covariance matrix:
 [[1.    0.903]
 [0.903 1.   ]]
```

This is the matrix $\begin{pmatrix}1&r\\r&1\end{pmatrix}$ from the book, with $r \approx 0.90$.

**Step 3: eigenvalues and eigenvectors.**

```python
eigenvalues, eigenvectors = np.linalg.eigh(C)
print("Eigenvalues:", eigenvalues.round(3))
print("Share of variance explained:", (eigenvalues / eigenvalues.sum()).round(3))
print("Main direction:", np.abs(eigenvectors[:, -1]).round(3))
```
<!--output-->
```text
Eigenvalues: [0.097 1.903]
Share of variance explained: [0.049 0.951]
Main direction: [0.707 0.707]
```

![Cloud of the 200 customers (standardized variables) and its main axis: the cloud is stretched along the diagonal and thin perpendicular to it.](figures/ch01-customer-cloud.png)

**Reading the result.** The largest eigenvalue (about 1.90) corresponds to the direction $(0.71, 0.71)$, the diagonal: the "active, high-spending customer" axis. It captures about **95%** of the variability, as the book's formula $(1+r)/2$ predicts. The second (0.10) corresponds to the perpendicular direction: "unusual spending for this number of visits". So we can summarize the two variables with a single one and lose only 5% of the information: this is the principle of principal component analysis (volume II).

> **Going further.** Try again with stronger noise (for example `rng.normal(0, 40, n)` for spending). How do the correlation and the main axis's share of the variance change? Compare with $(1+r)/2$.

### Application 1.4 — Summarizing a sales table with the SVD

*Section 1.1.4 of the book.*

**Context.** Weekly sales of 6 products over 8 weeks. The data are simulated with a simple rule: *sales = product popularity × week effect + noise*.

**Step 1: build the table.**

```python
rng = np.random.default_rng(7)
popularity = np.array([50, 30, 20, 12, 8, 5.0])                    # one level per product
season = np.array([1.0, 1.1, 0.9, 1.2, 1.5, 1.4, 1.0, 0.8])       # one effect per week
M = (np.outer(popularity, season) + rng.normal(0, 1.0, (6, 8))).round(0)
print(M.astype(int))
```
<!--output-->
```text
[[50 55 45 59 75 69 50 41]
 [30 32 27 36 45 41 30 25]
 [19 22 16 23 28 28 19 16]
 [12 13  8 14 18 17 10  9]
 [ 7  8  8  9 12 12  7  6]
 [ 5  6  3  6  9  5  6  4]]
```

**Step 2: the singular value decomposition.**

```python
U, s, Vt = np.linalg.svd(M)
share = 100 * s**2 / (s**2).sum()
print("singular values:", s.round(2))
print("share of energy per layer (%):", " ".join(f"{x:.2f}" for x in share))
```
<!--output-->
```text
singular values: [202.05   3.53   3.51   1.81   1.18   0.75]
share of energy per layer (%): 99.93 0.03 0.03 0.01 0.00 0.00
```

**Step 3: approximation with a single layer.**

```python
M1 = s[0] * np.outer(U[:, 0], Vt[0])
error = np.linalg.norm(M - M1) / np.linalg.norm(M)
print("relative error of rank 1:", round(error, 4))
print("numbers to store: 48 (table) versus", 6 + 8 + 1, "(layer 1)")
```
<!--output-->
```text
relative error of rank 1: 0.0271
numbers to store: 48 (table) versus 15 (layer 1)
```

![Observed sales (left), approximation with a single layer (center) and what is left (right). The color scale is the same for the first two panels.](figures/ch01-svd-sales.png)

**Reading the result.** The first singular value (about 202) is nearly sixty times larger than the second (about 3.5): 99.9% of the "energy" is in a single layer. A rank-1 approximation, which stores only 15 numbers instead of 48, reproduces the table with a relative error of about 2.7%. The SVD found the "popularity × season" structure without being told about it.

> **Going further.** Increase the noise (standard deviation 5 instead of 1) and watch how the first layer's share of the energy falls. From what noise level does the second layer become useful?

### Application 1.5 — At what sales level is profit highest?

*Section 1.2.1 of the book.*

**Context.** The weekly profit on a piece of pottery, as a function of the number $q$ of pieces sold, is $P(q) = -2q^2 + 80q - 300$.

**Step 1: look at the function.**

```python
def profit(q):
    return -2 * q**2 + 80 * q - 300

for q in [10, 15, 20, 25, 30]:
    print(f"q = {q:>2}   profit = ${profit(q)}")
```
<!--output-->
```text
q = 10   profit = $300
q = 15   profit = $450
q = 20   profit = $500
q = 25   profit = $450
q = 30   profit = $300
```

**Step 2: the derivative and marginal profit.** $P'(q) = -4q + 80$ is zero at $q = 20$. Compare the slope at $q = 10$ with the actual gain from the next piece.

```python
print(f"actual gain from the 11th piece: P(11) - P(10) = ${profit(11) - profit(10)}")
print(f"slope at q = 10                : P'(10) = -4*10 + 80 = ${-4 * 10 + 80}")
```
<!--output-->
```text
actual gain from the 11th piece: P(11) - P(10) = $38
slope at q = 10                : P'(10) = -4*10 + 80 = $40
```

**Step 3: confirm without the derivative**, by a numerical search for the maximum (we minimize $-P$).

```python
from scipy.optimize import minimize_scalar

res = minimize_scalar(lambda q: -profit(q), bounds=(0, 40), method="bounded")
print(f"numerical optimum: q = {res.x:.3f}, profit = ${-res.fun:.2f}")
```
<!--output-->
```text
numerical optimum: q = 20.000, profit = $500.00
```

![Weekly profit as a function of the number of pieces sold. At q = 10 the tangent rises with a slope of 40; at q = 20 it is horizontal: this is the peak.](figures/ch01-profit-tangents.png)

**Reading the result.** The peak is at $q = 20$, for a profit of \$500. The slope at $q=10$ (40 dollars) is close to the actual gain from the next piece (38 dollars): the derivative is exact for an infinitely small change, approximate for one piece.

> **Going further.** Fixed costs rise from \$300 to \$500. What happens to the optimal level? And to the maximum profit? (Explain why without recalculating.)

### Application 1.6 — The gradient of a line's error

*Section 1.2.2 of the book.*

**Context.** We fit $y = ax + b$ to three measurements $(1, 2)$, $(2, 3)$, $(3, 5)$; the loss is $L(a, b) = \sum_i (y_i - (ax_i + b))^2$.

**Step 1: the loss and its gradient**, written from the book's formulas.

```python
x = np.array([1.0, 2.0, 3.0])
y = np.array([2.0, 3.0, 5.0])

def loss(a, b):
    return np.sum((y - (a * x + b))**2)

def grad_loss(a, b):
    r = y - (a * x + b)
    return np.array([-2 * np.sum(x * r), -2 * np.sum(r)])

print("loss at (0, 0)    :", loss(0, 0))
print("gradient at (0, 0):", grad_loss(0, 0))
```
<!--output-->
```text
loss at (0, 0)    : 38.0
gradient at (0, 0): [-46. -20.]
```

We find the book's hand calculation again: $L = 38$ and a gradient of $(-46, -20)$.

**Step 2: check the gradient with small differences.** If the formula is right, the slope measured over a small step must agree.

```python
h = 1e-6
num_a = (loss(0 + h, 0) - loss(0 - h, 0)) / (2 * h)
num_b = (loss(0, 0 + h) - loss(0, 0 - h)) / (2 * h)
print("numerical gradient:", round(num_a, 4), round(num_b, 4))
```
<!--output-->
```text
numerical gradient: -46.0 -20.0
```

**Step 3: the bottom of the bowl.** At the point $(1.5, 1/3)$ the gradient must be zero.

```python
print("loss at (1.5, 1/3)    :", round(loss(1.5, 1 / 3), 4))
print("gradient at (1.5, 1/3):", grad_loss(1.5, 1 / 3).round(10) + 0)
```
<!--output-->
```text
loss at (1.5, 1/3)    : 0.1667
gradient at (1.5, 1/3): [0. 0.]
```

> **Going further.** Choose two other points $(a, b)$ and check that $-\nabla L$ does point in the direction where the loss decreases, by comparing `loss(a, b)` with `loss` after a small step of $-0.01\,\nabla L$.

### Application 1.7 — An order within the next three minutes?

*Section 1.2.3 of the book.*

**Context.** At peak time, an order arrives every 2 minutes on average. The waiting time $T$ (in minutes) follows an exponential distribution with density $f(t) = 0.5\,e^{-0.5\,t}$. What is the probability that $T \le 3$?

**Step 1: integrate with Riemann rectangles.**

```python
def riemann(f, a, b, n):
    width = (b - a) / n
    xs = a + width * np.arange(1, n + 1)
    return np.sum(f(xs)) * width

density = lambda t: 0.5 * np.exp(-0.5 * t)
for n in [3, 30, 300, 3000]:
    print(f"n = {n:>4} rectangles: P(T <= 3) ≈ {riemann(density, 0, 3, n):.5f}")
```
<!--output-->
```text
n =    3 rectangles: P(T <= 3) ≈ 0.59877
n =   30 rectangles: P(T <= 3) ≈ 0.75761
n =  300 rectangles: P(T <= 3) ≈ 0.77493
n = 3000 rectangles: P(T <= 3) ≈ 0.77668
```

**Step 2: compare with numerical integration and the formula.**

```python
from scipy.integrate import quad

p_quad, _ = quad(density, 0, 3)
print("numerical integration (quad):", round(p_quad, 5))
print("formula 1 - exp(-1.5)       :", round(1 - np.exp(-1.5), 5))
```
<!--output-->
```text
numerical integration (quad): 0.77687
formula 1 - exp(-1.5)       : 0.77687
```

**Step 3: the total area must be 1** (a condition every density must satisfy).

```python
total, _ = quad(density, 0, np.inf)
print("total area under the curve:", round(total, 5))
```
<!--output-->
```text
total area under the curve: 1.0
```

![Density of the waiting time until the next order. The shaded area between 0 and 3 minutes is 0.777: there is about a 78% chance that an order arrives within the next three minutes.](figures/ch01-waiting-density.png)

**Reading the result.** The rectangles converge to the exact value $1 - e^{-1.5} \approx 0.777$: about a 77.7% chance that an order arrives within 3 minutes.

> **Going further.** Use the formula to compute the probability of waiting **more than 5 minutes**, then check with `quad(density, 5, np.inf)`.

### Application 1.8 — Gradient descent to fit a line

*Section 1.3.3 of the book.*

**Context.** We go back to the three points $(1,2)$, $(2,3)$, $(3,5)$. We know that the optimal line is $y = 1.5\,x + 1/3$; let us see how gradient descent finds it, and how the learning rate $\eta$ and centering $x$ change everything.

**Step 1: the algorithm, written once and for all.**

```python
def gradient_descent(grad, theta0, eta, n_iter=1000, tol=1e-8):
    """Returns the final point and the path taken."""
    theta = np.array(theta0, dtype=float)
    path = [theta.copy()]
    for _ in range(n_iter):
        g = grad(theta)
        if np.linalg.norm(g) < tol:          # almost flat: stop
            break
        theta = theta - eta * g
        path.append(theta.copy())
    return theta, np.array(path)
```

**Step 2: the least-squares loss and its gradient.**

```python
x = np.array([1.0, 2.0, 3.0])
y = np.array([2.0, 3.0, 5.0])
X = np.column_stack([x, np.ones_like(x)])             # columns: x and 1  ->  theta = (a, b)

grad_L = lambda theta, X, y: -2 * X.T @ (y - X @ theta)
loss_L = lambda theta, X, y: np.sum((y - X @ theta)**2)

H = 2 * X.T @ X
print("eigenvalues of the Hessian:", np.linalg.eigvalsh(H).round(2))
```
<!--output-->
```text
eigenvalues of the Hessian: [ 0.72 33.28]
```

The learning rate must stay below $2/\lambda_{\max} = 2/33.28 \approx 0.060$.

**Step 3: an acceptable learning rate, then one that is too large.**

```python
theta, path = gradient_descent(lambda t: grad_L(t, X, y), [0, 0], eta=0.05, n_iter=5000, tol=1e-6)
print("eta = 0.05: iterations =", len(path) - 1, "   theta =", theta.round(4))

_, path = gradient_descent(lambda t: grad_L(t, X, y), [0, 0], eta=0.07, n_iter=15, tol=1e-6)
print("eta = 0.07: losses at steps 0, 5, 10, 15:", [float(round(loss_L(path[k], X, y), 1)) for k in (0, 5, 10, 15)])
```
<!--output-->
```text
eta = 0.05: iterations = 335    theta = [1.5    0.3333]
eta = 0.07: losses at steps 0, 5, 10, 15: [38.0, 652.5, 11256.2, 194234.4]
```

With $\eta = 0.05$, the descent converges to $(1.5, 0.3333)$ but needs **335 iterations**. With $\eta = 0.07$, the loss explodes.

**Step 4: center the variable $x$.** Replace $x = (1,2,3)$ with $x - \bar x = (-1,0,1)$, then return to the original intercept with $b = b' - a\,\bar x$.

```python
xc = x - x.mean()
Xc = np.column_stack([xc, np.ones_like(xc)])
print("eigenvalues (centered variable):", np.linalg.eigvalsh(2 * Xc.T @ Xc).round(3))

theta_c, path_c = gradient_descent(lambda t: grad_L(t, Xc, y), [0, 0], eta=0.15, n_iter=5000, tol=1e-6)
a, b_centered = theta_c
print("iterations =", len(path_c) - 1, "  back: a =", round(a, 4), " b =", round(b_centered - a * x.mean(), 4))
```
<!--output-->
```text
eigenvalues (centered variable): [4. 6.]
iterations = 18   back: a = 1.5  b = 0.3333
```

**18 iterations instead of 335**, for the same result. This is why variables are almost always centered and standardized.

**Step 5: compare with the exact solution** from the normal equations.

```python
print("normal equations:", np.linalg.solve(X.T @ X, X.T @ y).round(4))
```
<!--output-->
```text
normal equations: [1.5    0.3333]
```

![Path of gradient descent over the contour lines of the loss, with the raw variable (left) and the centered variable (right). The elongated bowl forces a zigzag; the almost round bowl lets us go straight to the goal.](figures/ch01-descent-2d.png)

> **Going further.** With the centered variable, try $\eta = 0.3$ (theoretical limit: $2/6 \approx 0.33$) then $\eta = 0.4$. How many iterations does it take, and what happens at 0.4?

### Application 1.9 — The price that maximizes revenue

*Section 1.3.4 of the book.*

**Context.** Eight prices were tested for a ceramic bowl, each for one week.

| Price $p$ (dollars) | 25 | 28 | 31 | 34 | 37 | 40 | 43 | 46 |
|-------------------|---|---|---|---|---|---|---|---|
| Sales $q$ (pieces) | 93 | 82 | 82 | 69 | 67 | 56 | 56 | 47 |

**Step 1: model the demand** as $q = \alpha + \beta p$, fitted by gradient descent on the **standardized** price (the variables are not on the same scale).

```python
price = np.array([25, 28, 31, 34, 37, 40, 43, 46], dtype=float)
sales = np.array([93, 82, 82, 69, 67, 56, 56, 47], dtype=float)

z = (price - price.mean()) / price.std()
Z = np.column_stack([z, np.ones_like(z)])
theta = np.zeros(2)
for _ in range(2000):                                  # gradient descent, learning rate 0.05
    theta = theta + 0.05 * 2 * Z.T @ (sales - Z @ theta)
    if np.linalg.norm(Z.T @ (sales - Z @ theta)) < 1e-6:
        break

beta = theta[0] / price.std()
alpha = theta[1] - theta[0] * price.mean() / price.std()
print(f"alpha = {alpha:.3f}   beta = {beta:.3f}")
print("check with np.polyfit:", np.polyfit(price, sales, 1).round(3)[::-1])
```
<!--output-->
```text
alpha = 143.944   beta = -2.111
check with np.polyfit: [143.944  -2.111]
```

Each dollar added to the price loses about 2.1 sales per week.

**Step 2: revenue and its maximum.** $R(p) = p\,(\alpha + \beta p)$, highest at $p^\star = -\alpha/(2\beta)$ since $\beta < 0$.

```python
p_opt = -alpha / (2 * beta)
R = lambda p: p * (alpha + beta * p)
print(f"optimal price p* = ${p_opt:.2f}")
for p in (p_opt, 40, 46):
    print(f"expected revenue at ${p:5.2f}: ${R(p):,.1f} per week")
```
<!--output-->
```text
optimal price p* = $34.09
expected revenue at $34.09: $2,453.7 per week
expected revenue at $40.00: $2,380.0 per week
expected revenue at $46.00: $2,154.3 per week
```

![Left: the eight measurements and the fitted demand line. Right: expected revenue by price, with its maximum near 34 dollars.](figures/ch01-demand-revenue.png)

**Reading the result.** The price that maximizes revenue is about \$34, for \$2,454 per week. At the current price of \$40, revenue would be \$2,380: lowering the price by \$6 would bring in a little over \$70 more per week, about 3%.

> ⚠️ **Caution.** Eight points and a very simple model: no idea of the uncertainty in $p^\star$, no account taken of costs (we maximize *revenue*), no guarantee outside the range of prices tested. Those questions belong to chapter 3 and volume II.

> **Going further.** Each bowl costs \$15 to produce. Maximize the **profit** $(p - 15)\,q(p)$ instead of revenue: is the optimal price higher or lower? Why?

### Application 1.10 — Splitting an advertising budget (Lagrange multipliers)

*Section 1.3.5 of the book.*

**Context.** We have \$1,000 to split between two advertising channels, $x$ dollars on channel A and $y$ dollars on channel B, with revenue $R(x, y) = 80\sqrt{x} + 120\sqrt{y}$ subject to $x + y = 1000$.

**Step 1: the solution from Lagrange's formula**, derived by hand in the book: $x = 1000/3.25$ and $y = 2.25\,x$.

```python
R2 = lambda v: 80 * np.sqrt(v[0]) + 120 * np.sqrt(v[1])
x_th = 1000 / 3.25
print("formula: x = %.1f, y = %.1f, revenue = %.2f" % (x_th, 1000 - x_th, R2([x_th, 1000 - x_th])))
```
<!--output-->
```text
formula: x = 307.7, y = 692.3, revenue = 4560.70
```

**Step 2: two independent checks.** A constrained numerical solver, then an exhaustive search along the constraint.

```python
from scipy.optimize import minimize

res = minimize(lambda v: -R2(v), x0=[500, 500], method="SLSQP", bounds=[(1e-6, None), (1e-6, None)],
               constraints=[{"type": "eq", "fun": lambda v: v[0] + v[1] - 1000}])
print("SLSQP solver      : x = %.1f, y = %.1f, revenue = %.2f" % (res.x[0], res.x[1], -res.fun))

grid = np.linspace(1, 999, 9981)
values = [R2([g, 1000 - g]) for g in grid]
i = int(np.argmax(values))
print("exhaustive search : x = %.1f, y = %.1f, revenue = %.2f" % (grid[i], 1000 - grid[i], values[i]))
```
<!--output-->
```text
SLSQP solver      : x = 307.7, y = 692.3, revenue = 4560.70
exhaustive search : x = 307.7, y = 692.3, revenue = 4560.70
```

**Step 3: the shadow price.** The multiplier $\lambda = 40/\sqrt{x}$ should equal the gain from \$1 more of budget.

```python
best = lambda B: R2([B / 3.25, B - B / 3.25])       # optimal split for a budget B
print("actual gain from $1 more:", round(best(1001) - best(1000), 4))
print("lambda multiplier       :", round(40 / np.sqrt(x_th), 4))
```
<!--output-->
```text
actual gain from $1 more: 2.2798
lambda multiplier       : 2.2804
```

**Reading the result.** Each extra dollar of budget brings in about \$2.28 of revenue; increasing the budget therefore pays off only if the gross margin is above $1/2.28 \approx 44\%$.

> **Going further.** Replace the coefficients (80, 120) with (80, 80). What split do you get, and why is it easier to predict?

### Application 1.11 — The graph of products bought together

*Sections 1.6.1 to 1.6.4 of the book.*

**Context.** Five products; two products are linked if at least one customer put them in the same basket. We want to measure how alike two baskets are, count paths, and find the shortest recommendation path.

**Step 1: sets and Jaccard similarity.**

```python
basket_a = {"bowl", "rug", "lamp"}
basket_b = {"bowl", "tray"}
print("union:", sorted(basket_a | basket_b), "  intersection:", sorted(basket_a & basket_b))
print("Jaccard(A, B) =", len(basket_a & basket_b) / len(basket_a | basket_b))
```
<!--output-->
```text
union: ['bowl', 'lamp', 'rug', 'tray']   intersection: ['bowl']
Jaccard(A, B) = 0.25
```

**Step 2: the graph as an adjacency list.**

```python
products = ["bowl", "rug", "lamp", "tray", "cushion"]
edges = [("bowl", "tray"), ("bowl", "rug"), ("rug", "lamp"),
         ("rug", "cushion"), ("lamp", "cushion")]
neighbors = {p: [] for p in products}
for a, b in edges:
    neighbors[a].append(b)
    neighbors[b].append(a)
print({p: len(v) for p, v in neighbors.items()})        # the degree of each product
```
<!--output-->
```text
{'bowl': 2, 'rug': 3, 'lamp': 2, 'tray': 1, 'cushion': 2}
```

**Step 3: the adjacency matrix and counting paths.**

```python
idx = {p: i for i, p in enumerate(products)}
A = np.zeros((5, 5), dtype=int)
for a, b in edges:
    A[idx[a], idx[b]] = A[idx[b], idx[a]] = 1

A2 = A @ A
print("paths of length 2, bowl -> lamp:", A2[idx["bowl"], idx["lamp"]])
print("triangles:", np.trace(np.linalg.matrix_power(A, 3)) // 6)
```
<!--output-->
```text
paths of length 2, bowl -> lamp: 1
triangles: 1
```

**Step 4: breadth-first search.**

```python
from collections import deque

def distances_from(start, neighbors):
    dist = {start: 0}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        for v in neighbors[current]:
            if v not in dist:
                dist[v] = dist[current] + 1
                queue.append(v)
    return dist

print(distances_from("tray", neighbors))
```
<!--output-->
```text
{'tray': 0, 'bowl': 1, 'rug': 2, 'lamp': 3, 'cushion': 3}
```

**Reading the result.** The two baskets have only one product in common out of four in total ($J = 0.25$). The rug (degree 3) is the most connected product. There is a single two-step path between the bowl and the lamp (bowl → rug → lamp), and a single triangle (rug, lamp, cushion). From the tray, the shortest recommendation chain to a lamp goes through the bowl and then the rug (distance 3).

> **Going further.** Add a sixth product, "candle", linked only to the cushion. Which distances from the tray change? How many triangles are there now?

## Exercises

*Try each exercise on paper or in a notebook **before** reading the solution. Increasing difficulty: ⭐ direct application, ⭐⭐ requires some reasoning, ⭐⭐⭐ synthesis.*

### Exercise 1.1 ⭐ — Cosine similarity (section 1.1.1)

Two customers are described by their purchases (bowls, rugs, lamps): $\mathbf{u}=(1,2,2)$ and $\mathbf{v}=(2,0,1)$. Compute their cosine similarity. Are they rather alike?

### Exercise 1.2 ⭐ — Matrix product and system (section 1.1.2)

Let $\mathbf{A}=\begin{pmatrix}2&1\\1&3\end{pmatrix}$ and $\mathbf{b}=\begin{pmatrix}5\\10\end{pmatrix}$. (a) Compute $\mathbf{A}^2$. (b) Solve $\mathbf{A}\mathbf{x}=\mathbf{b}$ by hand (by substitution), then check with NumPy.

### Exercise 1.3 ⭐⭐ — Eigenvalues (section 1.1.3)

Find the eigenvalues and some eigenvectors of $\mathbf{M}=\begin{pmatrix}4&1\\2&3\end{pmatrix}$. Check that the trace is the sum of the eigenvalues and the determinant their product.

### Exercise 1.4 ⭐ — Derivatives (section 1.2.1)

For $f(x)=x^3-6x^2+9x$, compute $f'$, find the points where the slope is zero, and use $f''$ to decide whether they are minima or maxima.

### Exercise 1.5 ⭐⭐ — Gradient (section 1.2.2)

For $f(x,y)=x^2+3y^2$, compute the gradient at $(1,1)$, then take **one step** of gradient descent with $\eta=0.1$. Has the value of $f$ decreased?

### Exercise 1.6 ⭐⭐ — Learning rate (section 1.3.3)

Let $f(x)=2(x-1)^2$. (a) Write the recurrence for gradient descent. (b) For which values of $\eta$ does it converge? (c) Which value of $\eta$ converges in a single step?

### Exercise 1.7 ⭐⭐ — Lagrange (section 1.3.5)

The owner has 10 meters of ribbon to go around a rectangle of fabric. What is the rectangle of largest area she can make? Use a Lagrange multiplier, that is, maximize $xy$ subject to $x+y=5$ (half the perimeter), and interpret $\lambda$.

### Exercise 1.8 ⭐⭐⭐ — Regression by hand (sections 1.3.3 and 1.3.4)

Candle sales as a function of temperature are: $x=(10,15,20,25)$ and $y=(40,35,28,22)$. (a) Fit the line $y=ax+b$ with the normal equations. (b) Find the result again by gradient descent on the **centered** variable. (c) Predict sales at 18 °C.

### Exercise 1.9 ⭐⭐ — Numerical analysis (section 1.5)

Explain why `0.1 * 3 == 0.3` is false in Python and write the correct test. Then give the number of digits lost for a condition number $\kappa=10^6$.

### Exercise 1.10 ⭐⭐ — Graphs (section 1.6)

In the co-purchase graph of application 1.11, use $\mathbf{A}^2$ to compute the number of paths of length 2 between "tray" and "rug", then between "bowl" and "cushion". Check by listing them by hand.

## Solutions

### Solution 1.1

$\mathbf{u}\cdot\mathbf{v}=1\cdot2+2\cdot0+2\cdot1=4$. $\lVert\mathbf{u}\rVert=\sqrt{1+4+4}=3$, $\lVert\mathbf{v}\rVert=\sqrt{4+0+1}=\sqrt5$. So $\cos\theta=\dfrac{4}{3\sqrt5}\approx0.596$.

```python
u = np.array([1, 2, 2]); v = np.array([2, 0, 1])
cos = u @ v / (np.linalg.norm(u) * np.linalg.norm(v))
print("cosine =", round(cos, 3), "  angle =", round(np.degrees(np.arccos(cos)), 1), "degrees")
```
<!--output-->
```text
cosine = 0.596   angle = 53.4 degrees
```

A cosine of 0.6 corresponds to an angle of about 53°: **moderately alike** (1 = identical, 0 = nothing in common). Both like bowls, but they differ on rugs.

### Solution 1.2

(a) $\mathbf{A}^2=\begin{pmatrix}2\cdot2+1\cdot1&2\cdot1+1\cdot3\\1\cdot2+3\cdot1&1\cdot1+3\cdot3\end{pmatrix}=\begin{pmatrix}5&5\\5&10\end{pmatrix}$. (b) The equations are $2x+y=5$ and $x+3y=10$. From the first: $y=5-2x$. Substituting: $x+15-6x=10$, so $-5x=-5$, $x=1$ and $y=3$.

```python
A = np.array([[2, 1], [1, 3]]); b = np.array([5, 10])
print(A @ A)
print("solution:", np.linalg.solve(A, b))
```
<!--output-->
```text
[[ 5  5]
 [ 5 10]]
solution: [1. 3.]
```

### Solution 1.3

The characteristic polynomial is $\det(\mathbf{M}-\lambda\mathbf{I})=(4-\lambda)(3-\lambda)-2=\lambda^2-7\lambda+10=(\lambda-5)(\lambda-2)$. The eigenvalues are $5$ and $2$. For $\lambda=5$: $(\mathbf{M}-5\mathbf{I})\mathbf{v}=\begin{pmatrix}-1&1\\2&-2\end{pmatrix}\mathbf{v}=\mathbf{0}$ gives $\mathbf{v}=(1,1)$. For $\lambda=2$: $\begin{pmatrix}2&1\\2&1\end{pmatrix}\mathbf{v}=\mathbf{0}$ gives $\mathbf{v}=(1,-2)$. Trace: $4+3=7=5+2$ ✓. Determinant: $4\cdot3-1\cdot2=10=5\times2$ ✓.

```python
M = np.array([[4, 1], [2, 3]])
eigenvalues, eigenvectors = np.linalg.eig(M)
print("eigenvalues:", np.sort(eigenvalues.real))
print("trace =", np.trace(M), "  det =", round(np.linalg.det(M), 6))
print("M @ (1,1) =", M @ np.array([1, 1]), " = 5 * (1,1)")
```
<!--output-->
```text
eigenvalues: [2. 5.]
trace = 7   det = 10.0
M @ (1,1) = [5 5]  = 5 * (1,1)
```

### Solution 1.4

$f'(x)=3x^2-12x+9=3(x-1)(x-3)$, which is zero at $x=1$ and $x=3$. $f''(x)=6x-12$. At $x=1$: $f''=-6<0$, a **local maximum** ($f(1)=4$). At $x=3$: $f''=6>0$, a **local minimum** ($f(3)=0$).

```python
f = lambda x: x**3 - 6*x**2 + 9*x
print("f(1) =", f(1), " f(3) =", f(3))
```
<!--output-->
```text
f(1) = 4  f(3) = 0
```

### Solution 1.5

$\nabla f=(2x,\,6y)$, so $\nabla f(1,1)=(2,6)$. The step: $(1,1)-0.1\,(2,6)=(0.8,\,0.4)$. Before: $f(1,1)=1+3=4$. After: $f(0.8,\,0.4)=0.64+3\cdot0.16=1.12$. The value has indeed decreased (from 4 to 1.12).

```python
grad = lambda p: np.array([2 * p[0], 6 * p[1]])
f2 = lambda p: p[0]**2 + 3 * p[1]**2
p = np.array([1.0, 1.0])
p_new = p - 0.1 * grad(p)
print(p_new, f2(p), round(f2(p_new), 2))
```
<!--output-->
```text
[0.8 0.4] 4.0 1.12
```

### Solution 1.6

(a) $f'(x)=4(x-1)$, so $x_{k+1}=x_k-4\eta(x_k-1)$, that is, $x_{k+1}-1=(1-4\eta)(x_k-1)$. (b) The gap to 1 is multiplied by $(1-4\eta)$ at each step; it tends to 0 if $|1-4\eta|<1$, that is, $0<\eta<\tfrac12$. (We recover $\eta<2/\lambda_{\max}$ with $f''=4$.) (c) The factor is zero if $\eta=\tfrac14$: we land on the minimum in a single step.

```python
for eta in (0.1, 0.25, 0.45, 0.5, 0.55):
    x = 5.0
    for _ in range(20):
        x = x - eta * 4 * (x - 1)
    print(f"eta = {eta:<5} -> x after 20 steps = {x:.6g}")
```
<!--output-->
```text
eta = 0.1   -> x after 20 steps = 1.00015
eta = 0.25  -> x after 20 steps = 1
eta = 0.45  -> x after 20 steps = 1.04612
eta = 0.5   -> x after 20 steps = 5
eta = 0.55  -> x after 20 steps = 154.35
```

### Solution 1.7

We maximize $g(x,y)=xy$ subject to $x+y=5$. Lagrangian: $\mathcal{L}=xy-\lambda(x+y-5)$. The conditions $\partial_x\mathcal{L}=y-\lambda=0$ and $\partial_y\mathcal{L}=x-\lambda=0$ give $x=y=\lambda$. The constraint gives $2\lambda=5$, so $x=y=2.5$ m: the **square** with sides of 2.5 m, with area $6.25\ \text{m}^2$. The multiplier $\lambda=2.5$ is the shadow price: one more meter of half-perimeter brings about 2.5 m² of extra area (the optimal area is $(c/2)^2$ and its derivative with respect to $c$ is $c/2=2.5$).

```python
from scipy.optimize import minimize
res = minimize(lambda v: -v[0] * v[1], x0=[1, 1],
               constraints={"type": "eq", "fun": lambda v: v[0] + v[1] - 5})
print(res.x.round(3), "area =", round(-res.fun, 3))
```
<!--output-->
```text
[2.5 2.5] area = 6.25
```

### Solution 1.8

(a) Build $\mathbf{X}$ with a column $x$ and a column of 1s, then solve $\mathbf{X}^\top\mathbf{X}\boldsymbol\theta=\mathbf{X}^\top\mathbf{y}$. (b) Center $x$ (mean 17.5), run gradient descent, then return to the original intercept with $b=b'-a\bar{x}$. (c) Evaluate the line at 18. Watch the learning rate: here the Hessian is $2\mathbf{X}_c^\top\mathbf{X}_c=\operatorname{diag}(250,\,8)$, so we need $\eta<2/250=0.008$; we will take $\eta=0.003$.

```python
x = np.array([10, 15, 20, 25.0]); y = np.array([40, 35, 28, 22.0])
X = np.column_stack([x, np.ones_like(x)])
a, b = np.linalg.solve(X.T @ X, X.T @ y)
print(f"(a) a = {a:.3f}  b = {b:.3f}")

xc = x - x.mean()
Xc = np.column_stack([xc, np.ones_like(xc)])
theta = np.zeros(2)
for _ in range(500):
    theta = theta - 0.003 * (-2 * Xc.T @ (y - Xc @ theta))
a2, b2 = theta[0], theta[1] - theta[0] * x.mean()
print(f"(b) a = {a2:.3f}  b = {b2:.3f}")
print("(c) sales at 18 °C:", round(a * 18 + b, 1))
```
<!--output-->
```text
(a) a = -1.220  b = 52.600
(b) a = -1.220  b = 52.600
(c) sales at 18 °C: 30.6
```

Reading: each extra degree loses about 1.2 candle sales; at 18 °C we expect about 31 candles.

### Solution 1.9

The number $0.1$ has no finite representation in base 2; `0.1 * 3` is `0.30000000000000004`, a different float from that of `0.3`. The right test is `math.isclose(0.1 * 3, 0.3)`. For $\kappa=10^6$ we lose about $\log_{10}\kappa=6$ significant digits out of the 16 available: about 10 are left.

```python
print(0.1 * 3, 0.1 * 3 == 0.3, math.isclose(0.1 * 3, 0.3))
```
<!--output-->
```text
0.30000000000000004 False True
```

### Solution 1.10

With the products in the order `["bowl","rug","lamp","tray","cushion"]` (indices 0 to 4), we read $(\mathbf{A}^2)_{\text{tray},\text{rug}}$ and $(\mathbf{A}^2)_{\text{bowl},\text{cushion}}$. By hand: tray—bowl—rug is the only two-step path from the tray to the rug (the tray has only one neighbor, the bowl), so 1. Bowl—rug—cushion is the only two-step path from the bowl to the cushion (the bowl's neighbors are the tray and the rug; only the rug touches the cushion), so 1.

```python
products = ["bowl", "rug", "lamp", "tray", "cushion"]
edges = [("bowl", "tray"), ("bowl", "rug"), ("rug", "lamp"),
         ("rug", "cushion"), ("lamp", "cushion")]
idx = {p: i for i, p in enumerate(products)}
A = np.zeros((5, 5), dtype=int)
for a_, b_ in edges:
    A[idx[a_], idx[b_]] = A[idx[b_], idx[a_]] = 1
A2 = A @ A
print("tray-rug    :", A2[idx["tray"], idx["rug"]])
print("bowl-cushion:", A2[idx["bowl"], idx["cushion"]])
```
<!--output-->
```text
tray-rug    : 1
bowl-cushion: 1
```
