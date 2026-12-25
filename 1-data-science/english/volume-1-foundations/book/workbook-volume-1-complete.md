# How to use this workbook

> "You learn to swim in the water, not in a book."

This **workbook** is the companion to volume I, *Foundations*. The book explains and proves; here, **you practice**. For each chapter of the book, it contains:

- **applications**: small guided studies, on realistic data, with code split into steps;
- **solved exercises**, graded by difficulty;
- and, at the end of the volume, the **project** that brings everything together, followed by a **self-assessment**.

The workbook is organized like the book: chapter 3 of the workbook goes with chapter 3 of the book. The sections of the book send you here with a line like this one:

> 📒 **Practice.** Workbook, chapter 3: application 3.1, exercises 3.1 to 3.4.

## How to work with this workbook

1. **Read the section of the book**, then open the matching chapter of the workbook.
2. **Try first.** Take a pencil and a sheet of paper. The exercises are done by hand, like the examples in the book. Do not look at the solution before you have made a serious attempt, even an unsuccessful one: the effort of searching is what makes you learn.
3. **Compare** with the solution. If your method is different but your result is right, that is perfectly fine; if it is wrong, find *where* the reasoning went off track.
4. **Redo** the exercise a few days later. An exercise solved once is luck; solved twice, it is a skill.

### Numbering and difficulty

| Mark | Meaning |
|---|---|
| **Exercise N.k** | the k-th exercise of chapter N (statement under "Exercises", solution under "Solutions") |
| **Application N.k** | the k-th guided application of chapter N |
| ⭐ | direct application: a definition, a calculation |
| ⭐⭐ | an exercise that asks you to combine two ideas |
| ⭐⭐⭐ | an exercise to think about: a proof, a modeling question, a trap |

Each exercise names the **section of the book** it puts into practice, so that you can go back to it.

## The data and the environment

From chapter 3 on, the applications use the datasets in the `data/` folder: a table of the shop's orders (`orders.csv`, 400 rows) and a small SQL database (`shop.db`). Everything is fictional and generated with a fixed seed: you will find exactly the same numbers as in the workbook.

To run the code, install the environment described in the book's foreword (not run here, because it installs packages on *your* machine):

```bash
python -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install numpy pandas scipy matplotlib seaborn
```

Each chapter of the workbook **stands alone**: it loads its own data and does its own imports, so you can start with any of them. The code is split into small steps, each followed by its output.

> 💡 **Checking an answer with Python.** For calculation exercises, the computer is an excellent grader *after* you have tried by hand. For example, to check a sum of fractions:

```python
from fractions import Fraction

print(Fraction(3, 4) + Fraction(5, 6))
```
<!--output-->
```text
19/12
```

The `fractions` module computes with exact values: we get $\frac{19}{12}$, the answer to the first question of the test below.

## Starting test

Take ten minutes and a pencil, and answer **without a calculator**. The answers come right after.

### Questions

1. Compute $\dfrac{3}{4} + \dfrac{5}{6}$.
2. Expand $(x + 2)^2$.
3. Solve $2x - 7 = 11$.
4. What is the mean of the numbers 4, 8, 15, 16, 23, 42?
5. You roll two fair dice. What is the probability that the sum is 7?
6. What is the derivative of $x^2$?
7. Compute $2^3 \times 2^4$.
8. What is $\log_{10}(1000)$?
9. An item costs \$120. A 25% discount is applied. What is the new price?
10. In one sentence: what is a "variable" for in programming?

### Answers

1. $\frac{3}{4} + \frac{5}{6} = \frac{9}{12} + \frac{10}{12} = \frac{19}{12}$.
2. $(x+2)^2 = x^2 + 4x + 4$.
3. $2x = 18$, so $x = 9$.
4. $(4+8+15+16+23+42)/6 = 108/6 = 18$.
5. There are $6 \times 6 = 36$ possible results, of which 6 give 7: (1, 6), (2, 5), (3, 4), (4, 3), (5, 2), (6, 1). Probability: $6/36 = 1/6$.
6. $2x$.
7. $2^{3+4} = 2^7 = 128$.
8. $3$, because $10^3 = 1000$.
9. $120 \times 0.75 = 90$ dollars.
10. A variable is a name for a value kept in memory (for example `price = 45.0`), which you can read again and change.

### Interpreting your score

- **8 to 10 correct answers**: you are ready. Start with chapter 1 of the book.
- **5 to 7**: read the book's "Quick refresher" first, then start.
- **Fewer than 5**: read the "Quick refresher" carefully, redoing the calculations by hand. It is not a matter of talent, only of practice.

## Quick refresher exercises

Five questions to check that the basics from the "Quick refresher" are in place. If you can answer them, you have everything you need to begin.

### Exercise 0.1 ⭐ — A tax (section R.1)

What is the final price of an \$80 item with a 19% tax?

### Exercise 0.2 ⭐ — A sum (section R.4)

What is $\sum_{i=1}^{4} i^2$?

### Exercise 0.3 ⭐ — A slope (section R.3)

What is the slope of $y = -3x + 10$?

### Exercise 0.4 ⭐ — A logarithm (section R.5)

Simplify $\ln(e^2 \times e^3)$.

### Exercise 0.5 ⭐ — Power and root (section R.2)

What is $\sqrt{81} + 2^{-1}$?

### Solutions to the quick refresher exercises

- **Solution 0.1.** $80 \times 1.19 = 95.2$, or \$95.20.
- **Solution 0.2.** $1 + 4 + 9 + 16 = 30$.
- **Solution 0.3.** $-3$: the line goes down by 3 when $x$ increases by 1.
- **Solution 0.4.** $\ln(e^2 \times e^3) = \ln(e^5) = 5$.
- **Solution 0.5.** $\sqrt{81} = 9$ and $2^{-1} = \frac12$, so $9 + 0.5 = 9.5$.


---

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


---

# Chapter 2: Probability — exercises and applications

> 🧭 This workbook chapter goes with chapter 2 of the book (probability, distributions, expected value and variance, the law of large numbers, the central limit theorem). The **applications** are small guided studies with code; the **exercises** are worked out by hand first, then checked by computer. You will need Python with NumPy and SciPy. ⭐ = direct application, ⭐⭐ = reasoning, ⭐⭐⭐ = synthesis.

## Applications

### Application 2.1 — Classifying customer reviews with Bayes' theorem

**Context.** The owner receives dozens of reviews a week. She has read and labeled 40 of them: 28 positive and 12 negative. For three keywords, she counted how many reviews of each type contain them:

| Word | Positive reviews (out of 28) | Negative reviews (out of 12) |
|---|---:|---:|
| "broken" | 2 | 9 |
| "fast" | 18 | 2 |
| "disappointed" | 1 | 8 |

**Goal.** Compute the probability that a new review is negative, based on the words it contains.

**Step 1: a single word, by hand.** A review contains "broken". With $P(\text{neg})=12/40=0.3$, $P(\text{broken}\mid\text{neg})=9/12$ and $P(\text{broken}\mid\text{pos})=2/28$, Bayes' theorem gives

$$P(\text{neg}\mid\text{broken})=\frac{0.75\times0.3}{0.75\times0.3+\tfrac{2}{28}\times0.7}=\frac{0.225}{0.225+0.05}\approx0.818.$$

**Step 2: several words at once.** The **naive** Bayes filter assumes that the words are independent *given the class*: we multiply the likelihoods of the words, also taking into account the words that are **absent** (probability $1-p$). Then we compare the two classes. Let us write it in a few lines:

```python
import numpy as np
n_pos, n_neg = 28, 12
seen = {"broken": (2, 9), "fast": (18, 2), "disappointed": (1, 8)}      # (positive reviews, negative reviews)

def prob_negative(present, smoothing=0):
    """P(negative | words present), the other words of the dictionary being absent."""
    likelihood = {"pos": n_pos / 40, "neg": n_neg / 40}                # priors
    for word, (kp, kn) in seen.items():
        pp = (kp + smoothing) / (n_pos + 2 * smoothing)
        pn = (kn + smoothing) / (n_neg + 2 * smoothing)
        likelihood["pos"] *= pp if word in present else 1 - pp
        likelihood["neg"] *= pn if word in present else 1 - pn
    return likelihood["neg"] / (likelihood["pos"] + likelihood["neg"])

print('"broken" and "disappointed", without "fast":', round(prob_negative({"broken", "disappointed"}), 4))
print('"fast" only                                :', round(prob_negative({"fast"}), 4))
```
<!--output-->
```text
"broken" and "disappointed", without "fast": 0.9949
"fast" only                                : 0.0102
```

The first review has a 99.5% chance of being negative; the second, only 1.0% (so it is almost certainly positive). Both the words that are present *and* the words that are absent weigh in the balance.

**Step 3: the zero trap.** A new word, "refund", appears in 0 positive reviews and 3 negative ones. Its likelihood for the positive class is 0: a single word like this is enough to crush all the information carried by the others, and the product is zero. The classic remedy is **Laplace smoothing**: we add 1 "fictitious" review to each count (and 2 to the total), so that no probability is ever left at zero.

```python
seen["refund"] = (0, 3)
review = {"broken", "fast", "refund"}
print("without smoothing:", round(prob_negative(review), 4))
print("with smoothing   :", round(prob_negative(review, smoothing=1), 4))
```
<!--output-->
```text
without smoothing: 1.0
with smoothing   : 0.7726
```

Without smoothing, the word never seen in a positive review forces a 100% probability of being negative, whatever the word "fast" says. With smoothing, we get 77%: a nuanced verdict, where the contradiction between "fast" and "refund" finally shows.

**Going further.** What happens when you change the prior (for example 50/50 instead of 70/30)? How sensitive is the result to the smoothing (try `smoothing=0.1`)?

### Application 2.2 — Seeing is believing: three results by simulation

**Context.** Three results in the chapter can seem unbelievable. Simulation is the best way to convince yourself: we play the game thousands of times and count.

**Part A — Monty Hall.** Three doors, one car; you choose door 0; the host opens a door without the car among the two others. Do you win more often by switching?

```python
import numpy as np
rng = np.random.default_rng(3)
car = rng.integers(0, 3, size=100_000)         # winning door in each game
# we always chose door 0; if we switch, we win exactly when 0 was wrong
print("wins when staying  :", round((car == 0).mean(), 3))
print("wins when switching:", round((car != 0).mean(), 3))
```
<!--output-->
```text
wins when staying  : 0.333
wins when switching: 0.667
```

**Part B — Birthdays.** In a group of $n$ people, what is the probability that at least two share a birthday? We compare the exact formula (using the complement) with a simulation of 20,000 groups.

```python
def exact(n):
    return 1 - np.prod([(365 - i) / 365 for i in range(n)])

rng = np.random.default_rng(7)
for n in (10, 23, 40):
    groups = rng.integers(0, 365, size=(20_000, n))
    simulated = np.mean([len(set(g)) < n for g in groups])       # is there a duplicate?
    print(f"n = {n:>2}: exact = {exact(n):.3f}   simulated = {simulated:.3f}")
```
<!--output-->
```text
n = 10: exact = 0.117   simulated = 0.119
n = 23: exact = 0.507   simulated = 0.503
n = 40: exact = 0.891   simulated = 0.892
```

**Part C — A Poisson process built from its waiting times.** Orders arrive at a rate of 3 per hour. We build the process **only** from exponential waiting times, then count the orders in each hour and compare with the Poisson distribution with parameter 3.

```python
from scipy import stats
rng = np.random.default_rng(15)
lam, n_hours = 3, 20_000
counts = np.empty(n_hours, dtype=int)
for h in range(n_hours):
    t, k = rng.exponential(1 / lam), 0
    while t <= 1.0:                       # as long as we are within the hour
        k += 1
        t += rng.exponential(1 / lam)     # waiting time until the next order
    counts[h] = k
print("mean, variance of the counts:", counts.mean().round(3), counts.var().round(3), "(theory: 3 and 3)")
for k in range(5):
    print(f"P(N = {k}): simulated = {(counts == k).mean():.4f}   Poisson(3) = {stats.poisson(3).pmf(k):.4f}")
```
<!--output-->
```text
mean, variance of the counts: 2.998 2.932 (theory: 3 and 3)
P(N = 0): simulated = 0.0493   Poisson(3) = 0.0498
P(N = 1): simulated = 0.1479   Poisson(3) = 0.1494
P(N = 2): simulated = 0.2207   Poisson(3) = 0.2240
P(N = 3): simulated = 0.2313   Poisson(3) = 0.2240
P(N = 4): simulated = 0.1688   Poisson(3) = 0.1680
```

Landmarks: in B, the gap between exact and simulated is never more than 0.004; in C, the mean of the counts is 2.998 and their variance 2.93.

**Questions.** (1) How large are the gaps between simulation and theory, and how do they change if you multiply the number of repetitions by 100? (2) In part C, is the observed variance close to the mean? What does that tell you about the Poisson distribution?

### Application 2.3 — Choosing a sample size: Chebyshev versus the CLT

**Context.** The shop wants to estimate its conversion rate (close to 0.205) to within ±2 points with 95% confidence. How many visitors must it observe? The book gives two answers: Chebyshev's bound (valid for any distribution, hence pessimistic) and that of the central limit theorem. Let us see what these two bounds are really worth.

**Step 1: the two sizes.**

```python
import numpy as np
p, eps = 0.205, 0.02
n_cheb = p * (1 - p) / (0.05 * eps**2)
n_clt = (1.96 / eps) ** 2 * p * (1 - p)
print(f"Chebyshev: {n_cheb:,.0f} visitors    CLT: {n_clt:,.0f} visitors    ratio: {n_cheb / n_clt:.2f}")
```
<!--output-->
```text
Chebyshev: 8,149 visitors    CLT: 1,565 visitors    ratio: 5.21
```

**Step 2: the actual coverage.** For a given size $n$, we simulate 100,000 samples and compute the proportion of them whose observed rate is within 2 points of the truth. This proportion should exceed 95%.

```python
rng = np.random.default_rng(6)
for n in (500, 1000, 1565, 3000, 8150):
    rates = rng.binomial(n, p, size=100_000) / n
    print(f"n = {n:>5}: coverage = {(np.abs(rates - p) <= eps).mean():.4f}")
```
<!--output-->
```text
n =   500: coverage = 0.7321
n =  1000: coverage = 0.8827
n =  1565: coverage = 0.9508
n =  3000: coverage = 0.9932
n =  8150: coverage = 1.0000
```

**Reading and questions.** Coverage goes from 73% with 500 visitors to 95.1% with 1,565: that is the CLT's prediction. At 8,150, it is 100% (to the precision of the simulation).

(1) What size is really needed? Is Chebyshev "wrong"? (2) At $n=8{,}150$, what is the coverage? What does "pessimistic bound" mean? (3) If the owner wants a margin of ±1 point instead of ±2, by how much must $n$ be multiplied? Check with the formula, then by simulation.

### Application 2.4 — A Markov chain: the long-run value of a customer

**Context.** Each month, a customer is Active (A), Occasional (O) or Inactive (I). The owner has estimated the transition matrix $\mathbf{P}$ (rows: current state; columns: next month's state) and the average monthly contribution of each state: \$30, \$10 and \$0. She is considering a win-back campaign that would raise the Inactive→Active probability from 0.10 to 0.20.

**Step 1: the current situation.** We compute the stationary distribution and the average monthly revenue it gives.

```python
import numpy as np
P = np.array([[0.80, 0.15, 0.05],
              [0.30, 0.50, 0.20],
              [0.10, 0.20, 0.70]])
value = np.array([30, 10, 0])

def stationary(P):
    """Eigenvector of P^T for the eigenvalue 1, normalized to sum to 1."""
    w, V = np.linalg.eig(P.T)
    pi = np.real(V[:, np.argmin(np.abs(w - 1))])
    return pi / pi.sum()

pi = stationary(P)
print("stationary distribution:", pi.round(3), f"  average monthly revenue: ${pi @ value:.2f}")
```
<!--output-->
```text
stationary distribution: [0.5  0.25 0.25]   average monthly revenue: $17.50
```

**Step 2: the win-back campaign.** We change the "Inactive" row (0.20 to Active, 0.20 to Occasional, so 0.60 of staying inactive) and recompute.

```python
P_campaign = P.copy()
P_campaign[2] = [0.20, 0.20, 0.60]
gain = stationary(P_campaign) @ value - pi @ value
print(f"new revenue: ${stationary(P_campaign) @ value:.2f}; gain: ${gain:.2f} per customer per month")
print(f"with 2,000 customers: ${gain * 2000:,.0f} per month")
```
<!--output-->
```text
new revenue: $19.30; gain: $1.80 per customer per month
with 2,000 customers: $3,596 per month
```

**Step 3: how far is the campaign worth pushing?** We vary the Inactive→Active probability from 0.10 to 0.40 (taking what we add away from "staying inactive").

```python
for q in (0.10, 0.20, 0.30, 0.40):
    Pq = P.copy(); Pq[2] = [q, 0.20, 0.80 - q]
    print(f"Inactive→Active = {q:.2f}: average monthly revenue = ${stationary(Pq) @ value:.2f}")
```
<!--output-->
```text
Inactive→Active = 0.10: average monthly revenue = $17.50
Inactive→Active = 0.20: average monthly revenue = $19.30
Inactive→Active = 0.30: average monthly revenue = $20.43
Inactive→Active = 0.40: average monthly revenue = $21.20
```

The successive gains get smaller: going from 0.10 to 0.20 brings in \$1.80 per customer per month, from 0.20 to 0.30 only \$1.13, and from 0.30 to 0.40 only \$0.77.

**Questions.** (1) What does each eigenvalue of $\mathbf{P}$ other than 1 represent? (2) If the campaign costs \$1.50 per customer per month, is it profitable for $q=0.20$? For $q=0.15$? (3) The model assumes that the transition probabilities are constant. Give two reasons why this is debatable.

### Application 2.5 — Diversification and the covariance matrix

**Context.** Two products have daily sales with mean 50 and standard deviation 10. The more negatively their sales are correlated, the more stable the total. We check the formula $\operatorname{Var}(X+Y)=\operatorname{Var}X+\operatorname{Var}Y+2\operatorname{Cov}(X,Y)$ over a range of correlations, then read a covariance matrix on simulated data.

**Part A — How the variability of the total depends on the correlation.**

```python
import numpy as np
rng = np.random.default_rng(8)
print("   rho   theoretical std   simulated std")
for rho in (-0.8, -0.5, 0.0, 0.5, 0.8):
    cov = [[100, rho * 100], [rho * 100, 100]]
    total = rng.multivariate_normal([50, 50], cov, size=100_000).sum(axis=1)
    print(f"{rho:+6.1f}   {np.sqrt(200 + 200 * rho):15.2f}   {total.std():13.2f}")
```
<!--output-->
```text
   rho   theoretical std   simulated std
  -0.8              6.32            6.34
  -0.5             10.00            9.97
  +0.0             14.14           14.14
  +0.5             17.32           17.30
  +0.8             18.97           18.97
```

**Part B — A covariance matrix with three variables.** Over 365 days, temperature influences visits, which influence sales.

```python
rng = np.random.default_rng(2)
n = 365
temperature = rng.normal(25, 6, n)
visits = 80 + 3 * temperature + rng.normal(0, 15, n)
sales = 0.2 * visits + rng.normal(0, 3, n)
data = np.column_stack([temperature, visits, sales])
print("covariances:\n", np.cov(data.T).round(1))
print("correlations:\n", np.corrcoef(data.T).round(2))
```
<!--output-->
```text
covariances:
 [[ 36.7 106.2  22.6]
 [106.2 529.4 107.1]
 [ 22.6 107.1  31.1]]
correlations:
 [[1.   0.76 0.67]
 [0.76 1.   0.84]
 [0.67 0.84 1.  ]]
```

The more negative the correlation, the more stable the total: the standard deviation goes from 18.97 for $\rho=+0.8$ to 6.32 for $\rho=-0.8$, and the simulation matches the theory to within 0.03.

**Questions.** (1) For what value of $\rho$ is the variability of the total smallest, and what is it? (2) In part B, explain why the temperature-sales correlation (0.67) is weaker than the two others. (3) Compute $\operatorname{Var}(\text{visits}+\text{sales})$ by hand from the covariance matrix, then check with `np.var(data[:,1]+data[:,2], ddof=1)`.

### Application 2.6 — Spending "with zeros": a mixed distribution

**Context.** A visitor spends \$0 with a probability of 70%; otherwise their spending follows an exponential distribution with mean \$80. We compute the summaries of this mixed distribution by hand, then check them by simulation and see why a single number is not enough.

**By hand.** $E[X]=0.3\times80=24$. For the variance: $E[X^2]=0.3\times E[Y^2]$ with $Y\sim\text{Exp}$ of mean 80, so $E[Y^2]=2\times80^2=12{,}800$ and $E[X^2]=3{,}840$; hence $\operatorname{Var}(X)=3{,}840-24^2=3{,}264$ and $\sigma\approx57.1$.

```python
import numpy as np
rng = np.random.default_rng(31)
n = 500_000
buys = rng.random(n) < 0.3
spending = np.where(buys, rng.exponential(80, size=n), 0.0)
print("share of zeros    :", round((spending == 0).mean(), 4))
print("mean, std         :", spending.mean().round(2), spending.std().round(2), "(theory: 24 and 57.1)")
print("median            :", np.median(spending).round(2))
print("mean among buyers :", spending[buys].mean().round(2))
```
<!--output-->
```text
share of zeros    : 0.6998
mean, std         : 24.03 57.09 (theory: 24 and 57.1)
median            : 0.0
mean among buyers : 80.04
```

The simulation gives 70.0% of zeros, a mean of 24.03 and a standard deviation of 57.09 (theory: 24 and 57.1); the median is zero, and the average spending of buyers alone is 80.04.

**Questions.** (1) What is the median of $X$ in theory? Why do the mean and the median tell opposite stories? (2) How would you present this spending to the owner in two numbers rather than one? (3) What share of total revenue comes from the 10% of customers who spend the most? Estimate it with `np.sort` and `cumsum`.

## Exercises

### Exercise 2.1 ⭐ — Union (section 2.1)
For a newsletter: $P(\text{opens})=0.35$, $P(\text{clicks})=0.25$, $P(\text{opens and clicks})=0.10$. What is the probability that a recipient does **at least one** of the two? That they do **neither**?

### Exercise 2.2 ⭐⭐ — Bayes (section 2.1)
At a supplier, 2% of items are defective. An automatic inspection flags 90% of defective items, but also 4% of good items. An item is flagged: what is the probability that it really is defective? Interpret the result.

### Exercise 2.3 ⭐ — "At least one" (section 2.1)
Each parcel has a 2% chance of being damaged, independently of the others. (a) Probability that at least one parcel is damaged out of 50? (b) How many parcels does it take for this probability to exceed 90%?

### Exercise 2.4 ⭐ — Binomial (section 2.2)
Out of 15 visitors from an ad, each one buys with probability 0.3. Compute $P(X=5)$, the expected value and standard deviation of $X$, and $P(X\ge8)$.

### Exercise 2.5 ⭐⭐ — Poisson and exponential (section 2.2)
Customer service receives 4 calls per hour on average (Poisson process). (a) Probability of receiving **no** calls during half an hour? (b) The waiting time between two calls is exponential: what is its mean, and what is the probability of waiting more than 20 minutes? (c) You have already waited 10 minutes without a call: what is the probability of waiting **another** 20 minutes?

### Exercise 2.6 ⭐⭐ — Normal (section 2.2)
The weight of shipped parcels follows $\mathcal N(500\text{ g},\ 40^2)$. (a) Probability that a parcel weighs less than 450 g? (b) Between 460 and 540 g? (c) What weight is exceeded by only 1% of parcels?

### Exercise 2.7 ⭐⭐ — Expected value and variance (section 2.3)
A loyalty game pays out: \$0 with probability 0.80; \$10 with probability 0.15; \$50 with probability 0.05. Compute the expected value, variance and standard deviation of the winnings. If it costs \$5 to play, is the game favorable to the customer? And if the customer plays 100 times, what are the expected value and standard deviation of the total winnings?

### Exercise 2.8 ⭐⭐ — Covariance (section 2.3)
Five customers reported their delivery time ($x=1,2,3,4,5$ days) and their satisfaction ($y=2,4,5,4,5$ out of 5). Compute by hand the covariance (dividing by $n$), the variance of each variable and the correlation. Check with NumPy.

### Exercise 2.9 ⭐⭐⭐ — Central limit theorem (section 2.4)
A customer's basket has a mean of \$45 and a standard deviation of \$30 (a very skewed distribution). We observe 100 customers. (a) What is the approximate distribution of the mean? (b) Probability that the mean exceeds \$50? (c) How many customers must we observe for the standard error of the mean to be below \$1? (d) Check (b) by simulation. Careful: an exponential distribution with mean 45 has a standard deviation of 45, not 30; which skewed distribution with mean 45 and standard deviation 30 can you use instead?

### Exercise 2.10 ⭐⭐⭐ — Markov chain (section 2.6)
Each day, a machine is either **working** (W) or **down** (D). If it is working, it breaks down the next day with probability 0.1. If it is down, it is repaired the next day with probability 0.4. (a) Write the transition matrix. (b) If it is working today, what is the probability that it will be working the day after tomorrow? (c) What proportion of the time is it down in the long run?

## Solutions

### Solution 2.1
$P(\text{at least one})=0.35+0.25-0.10=0.50$. Neither: $1-0.50=0.50$. (We subtract the intersection so as not to count it twice; the complement of "at least one" is "neither".)

### Solution 2.2
Out of 10,000 items: 200 defective, of which 180 are flagged; 9,800 good, of which 392 are flagged by mistake. Total flagged: 572, of which 180 rightly so: $180/572\approx0.315$.

```python
p_def, sens, false_alarm = 0.02, 0.90, 0.04
p_flag = sens * p_def + false_alarm * (1 - p_def)
print("P(defective | flagged) =", round(sens * p_def / p_flag, 4))
```
<!--output-->
```text
P(defective | flagged) = 0.3147
```

Only **31.5%**: even with a good inspection, **two flagged items out of three are fine**, because defects are rare (base rate fallacy). A flag justifies a second check rather than automatic rejection.

### Solution 2.3
(a) $1-0.98^{50}\approx0.636$. (b) We want $1-0.98^n>0.9\iff0.98^n<0.1\iff n>\dfrac{\ln0.1}{\ln0.98}\approx113.97$, so **114 parcels**.

```python
import numpy as np
from scipy import stats
print("(a)", round(1 - 0.98**50, 4))
print("(b)", np.log(0.1) / np.log(0.98), "-> n =", int(np.ceil(np.log(0.1) / np.log(0.98))))
```
<!--output-->
```text
(a) 0.6358
(b) 113.97408559184939 -> n = 114
```

### Solution 2.4
$P(X=5)=\binom{15}5\,0.3^5\,0.7^{10}$. $E[X]=np=4.5$; $\sigma=\sqrt{np(1-p)}=\sqrt{3.15}\approx1.775$; $P(X\ge8)=1-P(X\le7)$.

```python
X = stats.binom(15, 0.3)
print("P(X=5)  =", round(X.pmf(5), 4))
print("E, sigma=", X.mean(), round(X.std(), 3))
print("P(X>=8) =", round(X.sf(7), 4))
```
<!--output-->
```text
P(X=5)  = 0.2061
E, sigma= 4.5 1.775
P(X>=8) = 0.05
```

### Solution 2.5
(a) Over half an hour, $N\sim\text{Poisson}(4\times0.5=2)$: $P(N=0)=e^{-2}\approx0.135$. (b) The waiting time is $\text{Exp}(4/\text{h})$, with mean $1/4$ h $=15$ min. 20 min $=1/3$ h: $P(T>1/3)=e^{-4/3}\approx0.264$. (c) By the memoryless property, the probability is the same: **0.264**.

```python
print("(a)", round(np.exp(-2), 4), round(stats.poisson(2).pmf(0), 4))
T = stats.expon(scale=1 / 4)               # unit: hour
print("(b)", round(T.sf(1 / 3), 4))
print("(c)", round(T.sf(10 / 60 + 1 / 3) / T.sf(10 / 60), 4))
```
<!--output-->
```text
(a) 0.1353 0.1353
(b) 0.2636
(c) 0.2636
```

### Solution 2.6
(a) $z=(450-500)/40=-1.25$, $P=\Phi(-1.25)\approx0.106$. (b) $z$ from $-1$ to $+1$: $\approx0.683$. (c) $z_{0.99}\approx2.326$, so $500+2.326\times40\approx593$ g.

```python
W = stats.norm(500, 40)
print("(a)", round(W.cdf(450), 4))
print("(b)", round(W.cdf(540) - W.cdf(460), 4))
print("(c)", round(W.ppf(0.99), 1))
```
<!--output-->
```text
(a) 0.1056
(b) 0.6827
(c) 593.1
```

### Solution 2.7
$E=0.15\times10+0.05\times50=1.5+2.5=4$ dollars. $E[X^2]=0.15\times100+0.05\times2500=15+125=140$, $\operatorname{Var}=140-16=124$, $\sigma\approx11.1$ dollars. At \$5 a game, the expected **net gain** is $4-5=-1$ dollar: unfavorable on average (it favors the shop). Over 100 (independent) games: expected value $100\times4=400$ dollars, variance $100\times124=12{,}400$, standard deviation $\sqrt{12400}\approx111$ dollars. Notice that the relative standard deviation shrinks: 111/400 = 28% against 11.1/4 = 278% for a single game.

```python
winnings = np.array([0, 10, 50]); probs = np.array([0.8, 0.15, 0.05])
E = (winnings * probs).sum(); V = (winnings**2 * probs).sum() - E**2
print("E =", E, " Var =", round(V, 2), " sigma =", round(np.sqrt(V), 2))
print("100 games: E =", 100 * E, " sigma =", round(np.sqrt(100 * V), 1))
```
<!--output-->
```text
E = 4.0  Var = 124.0  sigma = 11.14
100 games: E = 400.0  sigma = 111.4
```

### Solution 2.8
Means $\bar x=3$, $\bar y=4$. Deviations: $x-\bar x=(-2,-1,0,1,2)$, $y-\bar y=(-2,0,1,0,1)$. Products: $4,0,0,0,2$, which add up to 6, so $\operatorname{Cov}=6/5=1.2$. $\operatorname{Var}(x)=(4+1+0+1+4)/5=2$; $\operatorname{Var}(y)=(4+0+1+0+1)/5=1.2$. $\rho=\dfrac{1.2}{\sqrt{2\times1.2}}=\dfrac{1.2}{1.549}\approx0.775$. Reading: the correlation is *positive*: the slower the delivery, the higher the satisfaction? That is not plausible: with only five points, it is probably an accident of the sample. In chapter 3 we will see how to test whether an observed correlation is significant.

```python
x = np.array([1, 2, 3, 4, 5.0]); y = np.array([2, 4, 5, 4, 5.0])
print("cov =", ((x - x.mean()) * (y - y.mean())).mean(), "  var x, y =", x.var(), y.var())
print("rho =", round(np.corrcoef(x, y)[0, 1], 4))
```
<!--output-->
```text
cov = 1.2   var x, y = 2.0 1.2
rho = 0.7746
```

### Solution 2.9
(a) By the CLT, $\bar X_{100}\approx\mathcal N(45,\ 30^2/100)=\mathcal N(45,\ 3^2)$: a standard error of \$3. (b) $z=(50-45)/3\approx1.667$, $P(\bar X>50)\approx0.048$. (c) $\sigma/\sqrt n<1\iff n>900$, so at least 901 customers. (d) For the simulation, an exponential with mean 45 has a standard deviation of **45** (not 30), so it will not do. We use a Gamma distribution with mean 45 and standard deviation 30 (shape $k=(45/30)^2=2.25$, scale $\theta=30^2/45=20$). The simulation gives 5.1% against 4.8% from the CLT: the gap comes from the skewness that remains at $n=100$.

```python
print("(b) CLT:", round(stats.norm(45, 3).sf(50), 4))
rng = np.random.default_rng(9)
samples = rng.gamma(shape=2.25, scale=20, size=(100_000, 100))
print("mean, std of the simulated basket:", samples.mean().round(2), samples.std().round(2))
print("(b) simulated:", round((samples.mean(axis=1) > 50).mean(), 4))
print("(c) n must exceed:", (30 / 1) ** 2)
```
<!--output-->
```text
(b) CLT: 0.0478
mean, std of the simulated basket: 45.01 30.0
(b) simulated: 0.0512
(c) n must exceed: 900.0
```

### Solution 2.10
(a) $\mathbf{P}=\begin{pmatrix}0.9&0.1\\0.4&0.6\end{pmatrix}$ (rows W, D). (b) $\mathbf{P}^2_{WW}=0.9\times0.9+0.1\times0.4=0.85$. (c) We look for $\boldsymbol\pi=(\pi_W,\pi_D)$ with $\boldsymbol\pi\mathbf P=\boldsymbol\pi$: from the second column, $0.1\pi_W+0.6\pi_D=\pi_D$, that is $0.1\pi_W=0.4\pi_D$, so $\pi_W=4\pi_D$; with $\pi_W+\pi_D=1$: $\pi_D=0.2$. The machine is down **20% of the time** in the long run.

```python
P = np.array([[0.9, 0.1], [0.4, 0.6]])
print("P^2[W,W] =", np.linalg.matrix_power(P, 2)[0, 0].round(4))
w, V = np.linalg.eig(P.T)
pi = np.real(V[:, np.argmin(np.abs(w - 1))]); pi /= pi.sum()
print("stationary distribution:", pi.round(3))
```
<!--output-->
```text
P^2[W,W] = 0.85
stationary distribution: [0.8 0.2]
```


---

# Chapter 3: Statistics — exercises and applications

> 🧭 This workbook chapter goes with chapter 3 of the book (descriptive statistics, estimation, confidence intervals, tests, power, surveys, nonparametric methods). It contains **seven guided applications** (with the full code of the simulations that the book does not show) and **twelve solved exercises**. All the applications work on the dataset of 400 orders, `data/orders.csv`, described in section 3.1.2 of the book. Try by hand first, then check with code, and only then read the solution. ⭐ = direct application, ⭐⭐ = requires some reasoning, ⭐⭐⭐ = synthesis.

## Setup

The loading step below serves all the applications.

```python
import numpy as np
import pandas as pd
from scipy import stats

df = pd.read_csv("data/orders.csv")      # channel, amount, delivery_days, satisfaction
m = df["amount"]
print(df.shape)
```
<!--output-->
```text
(400, 4)
```

## Applications

### Application 3.1 — Describing a set of orders

*Section 3.1 of the book.*

**Context.** The owner hands you 400 orders and asks for a faithful portrait **before** any analysis. You will summarize, look at the shape, compare the channels, then link delivery time and satisfaction.

**Step 1: location and spread of the amount.**

```python
summary = pd.DataFrame({"mean": m.mean(), "median": m.median(), "std dev": m.std(),
                        "IQR": m.quantile(0.75) - m.quantile(0.25)}, index=["amount"])
print(summary.round(2))
print(m.quantile([0.05, 0.25, 0.5, 0.75, 0.95]).round(1).to_dict())
```
<!--output-->
```text
         mean  median  std dev    IQR
amount  60.25    51.0    38.02  41.65
{0.05: 19.0, 0.25: 34.2, 0.5: 51.0, 0.75: 75.8, 0.95: 128.6}
```

The mean is above the median: this is the sign of right skew, which the next step quantifies.

**Step 2: the shape.** We measure skewness, count the outliers (the $1.5\times\text{IQR}$ rule) and check whether the logarithm restores symmetry.

```python
q1, q3 = m.quantile([0.25, 0.75])
threshold = q3 + 1.5 * (q3 - q1)
print("skewness:", round(stats.skew(m), 2), "  skewness of the logarithm:", round(stats.skew(np.log(m)), 2))
print(f"outliers (> ${threshold:.1f}):", int((m > threshold).sum()))
print(df.loc[m > threshold, "channel"].value_counts().to_dict())
```
<!--output-->
```text
skewness: 1.75   skewness of the logarithm: -0.07
outliers (> $138.3): 17
{'Shop': 9, 'Website': 6, 'Social': 2}
```

**Step 3: compare the channels.**

```python
by_channel = df.groupby("channel").agg(orders=("amount", "size"), mean_amount=("amount", "mean"),
                                       median_amount=("amount", "median"), mean_delivery=("delivery_days", "mean"),
                                       satisfaction=("satisfaction", "mean")).round(2)
print(by_channel)
```
<!--output-->
```text
         orders  mean_amount  median_amount  mean_delivery  satisfaction
channel                                                                 
Shop        114        74.81          64.85           0.00          4.49
Social      138        49.01          41.50           4.49          3.72
Website     148        59.50          49.50           4.70          3.79
```

**Step 4: link delivery time and satisfaction.**

```python
print("Pearson:", round(df["delivery_days"].corr(df["satisfaction"]), 2),
      " Spearman:", round(stats.spearmanr(df["delivery_days"], df["satisfaction"]).statistic, 2))
classes = pd.cut(df["delivery_days"], [-1, 0, 3, 6, 20], labels=["pickup", "1-3 d", "4-6 d", "7 d +"])
print(df.groupby(classes, observed=True)["satisfaction"].agg(["size", "mean"]).round(2))
```
<!--output-->
```text
Pearson: -0.53  Spearman: -0.51
               size  mean
delivery_days            
pickup          114  4.49
1-3 d            88  4.03
4-6 d           156  3.76
7 d +            42  3.17
```

> **Your turn.** Write a five-line portrait of the orders for the owner (one sentence on the center, one on the spread, one on the shape, one on the channels, one on delivery time). Which of the summaries is unreliable if you keep the shop when computing the link between delivery time and satisfaction, and why?

### Application 3.2 — Bias, variance and maximum likelihood by simulation

*Section 3.2 of the book.*

**Context.** We check by simulation what the theory claims, then compare two distributions for the amounts.

**Step 1: divide by $n$ or by $n-1$?** One hundred thousand samples of size 5 from a distribution with variance 1.

```python
rng = np.random.default_rng(3)
x = rng.normal(0, 1, size=(100_000, 5))
v_n, v_n1 = x.var(axis=1, ddof=0), x.var(axis=1, ddof=1)
print("mean, dividing by n   :", round(v_n.mean(), 3), "  (theory 0.8)")
print("mean, dividing by n-1 :", round(v_n1.mean(), 3))
```
<!--output-->
```text
mean, dividing by n   : 0.801   (theory 0.8)
mean, dividing by n-1 : 1.001
```

**Step 2: the mean squared error.** Bias is a flaw, but it is not the only criterion (3.2.2). Let us compute the MSE of the two estimators of the variance (the true value is 1):

```python
print("MSE, dividing by n   :", round(((v_n - 1) ** 2).mean(), 3), "  (theory 0.36)")
print("MSE, dividing by n-1 :", round(((v_n1 - 1) ** 2).mean(), 3), "  (theory 0.50)")
```
<!--output-->
```text
MSE, dividing by n   : 0.358   (theory 0.36)
MSE, dividing by n-1 : 0.497   (theory 0.50)
```

The **biased** estimator has a lower MSE: it is a little off-center but much less variable. This illustrates the decomposition $\text{MSE}=\text{Var}+\text{Bias}^2$.

**Step 3: numerical maximum likelihood for a Gamma distribution.**

```python
from scipy import optimize

def neg_loglik(params, x):
    k, theta = params
    return np.inf if k <= 0 or theta <= 0 else -stats.gamma.logpdf(x, a=k, scale=theta).sum()

xbar, s2 = m.mean(), m.var()
start = [xbar**2 / s2, s2 / xbar]                      # estimate by moments
res = optimize.minimize(neg_loglik, start, args=(m.to_numpy(),), method="Nelder-Mead")
print("moments:", np.round(start, 3), "  log-likelihood =", round(-neg_loglik(start, m.to_numpy()), 1))
print("MLE    :", np.round(res.x, 3), "  log-likelihood =", round(-res.fun, 1))
```
<!--output-->
```text
moments: [ 2.511 23.991]   log-likelihood = -1942.2
MLE    : [ 3.001 20.074]   log-likelihood = -1938.9
```

**Step 4: Gamma or log-normal?** Both distributions have two parameters, so we can compare their maximum log-likelihoods directly.

```python
k, _, theta = stats.gamma.fit(m, floc=0)
s, _, scale = stats.lognorm.fit(m, floc=0)
print("Gamma     :", round(stats.gamma.logpdf(m, k, 0, theta).sum(), 1))
print("Log-normal:", round(stats.lognorm.logpdf(m, s, 0, scale).sum(), 1))
```
<!--output-->
```text
Gamma     : -1938.9
Log-normal: -1931.0
```

> **Your turn.** Which of the two distributions describes the amounts better? Is the gap large? How would you decide if the two models had different numbers of parameters (Akaike's criterion)?

### Application 3.3 — Confidence intervals: coverage and bootstrap

*Section 3.3 of the book.*

**Step 1: what does "95%" mean?** We treat the 400 orders as the population, draw 20,000 samples of 40 orders (without replacement) and count the Student intervals that contain the true mean.

```python
rng = np.random.default_rng(21)
population, mu, n_sample = m.to_numpy(), m.mean(), 40
t_crit = stats.t.ppf(0.975, n_sample - 1)
covered, widths = 0, []
for _ in range(20_000):
    e = rng.choice(population, size=n_sample, replace=False)
    half = t_crit * e.std(ddof=1) / np.sqrt(n_sample)
    covered += abs(e.mean() - mu) <= half
    widths.append(2 * half)
print("coverage:", round(covered / 20_000, 4), "  average width: $" + str(round(np.mean(widths), 2)))
```
<!--output-->
```text
coverage: 0.9451   average width: $23.88
```

**Step 2: the bootstrap.** A "percentile" interval for the median and for the 90th percentile of the amounts.

```python
rng = np.random.default_rng(42)
B = 10_000
draws = rng.choice(population, size=(B, len(population)), replace=True)
for name, stat in [("median", np.median), ("90th percentile", lambda a, axis: np.percentile(a, 90, axis=axis))]:
    values = stat(draws, axis=1)
    print(f"{name:15s} observed = {stat(population, axis=0):6.1f}   95% CI = {np.percentile(values, [2.5, 97.5]).round(1)}")
```
<!--output-->
```text
median          observed =   51.0   95% CI = [47.3 55.1]
90th percentile observed =  107.4   95% CI = [ 98.1 119.1]
```

**Step 3: Wald versus Wilson, exact coverage.** For a true proportion $p$ and a sample of size $n$, we can compute the coverage **without simulation**: we add up the binomial probabilities of the results $k$ whose interval contains $p$.

```python
def coverage(n, p, method):
    k = np.arange(n + 1); ph = k / n; z = 1.96
    if method == "Wald":
        half = z * np.sqrt(ph * (1 - ph) / n); lo, hi = ph - half, ph + half
    else:
        center = (k + z**2 / 2) / (n + z**2)
        half = z / (n + z**2) * np.sqrt(k * (n - k) / n + z**2 / 4); lo, hi = center - half, center + half
    return float((stats.binom.pmf(k, n, p) * ((lo <= p) & (p <= hi))).sum())

for n, p in [(20, 0.05), (20, 0.30), (100, 0.05), (1000, 0.20)]:
    print(f"n = {n:>4}, p = {p:.2f}: Wald {coverage(n, p, 'Wald'):.3f}   Wilson {coverage(n, p, 'Wilson'):.3f}")
```
<!--output-->
```text
n =   20, p = 0.05: Wald 0.639   Wilson 0.925
n =   20, p = 0.30: Wald 0.947   Wilson 0.975
n =  100, p = 0.05: Wald 0.877   Wilson 0.966
n = 1000, p = 0.20: Wald 0.947   Wilson 0.947
```

> **Your turn.** For which $(n,p)$ is the Wald method far below 95%? Is this consistent with the book's advice (3.3.4)?

### Application 3.4 — Comparing the three channels

*Section 3.4 of the book.*

**Context.** There are three possible comparisons between channels. For each one: Welch's test, a confidence interval of the difference and Cohen's $d$; then a Holm correction to account for the three tests (3.5.5).

```python
from itertools import combinations
groups = {c: g["amount"].to_numpy() for c, g in df.groupby("channel")}
rows = []
for a, b in combinations(["Shop", "Website", "Social"], 2):
    x, y = groups[a], groups[b]
    t = stats.ttest_ind(x, y, equal_var=False)
    ci = t.confidence_interval()
    s_pooled = np.sqrt(((len(x) - 1) * x.var(ddof=1) + (len(y) - 1) * y.var(ddof=1)) / (len(x) + len(y) - 2))
    rows.append({"comparison": f"{a} - {b}", "gap": x.mean() - y.mean(), "CI_low": ci.low,
                 "CI_high": ci.high, "p": t.pvalue, "Cohen_d": (x.mean() - y.mean()) / s_pooled})
tab = pd.DataFrame(rows)
```

```python
# Holm: sort the p-values, multiply the k-th smallest by (m - k + 1), then make the sequence increasing
order = tab["p"].argsort().to_numpy()
raw, adjusted, current = tab["p"].to_numpy(), np.empty(3), 0.0
for rank, i in enumerate(order):
    current = max(current, min(1.0, (3 - rank) * raw[i]))
    adjusted[i] = current
tab["p_Holm"] = adjusted
with pd.option_context("display.float_format", "{:.4g}".format, "display.width", 120):
    print(tab.to_string(index=False))
```
<!--output-->
```text
      comparison   gap  CI_low  CI_high         p  Cohen_d    p_Holm
  Shop - Website 15.31   5.571    25.04  0.002188   0.3889  0.004377
   Shop - Social  25.8   16.66    34.94 8.016e-08   0.7222 2.405e-07
Website - Social 10.49   2.393    18.59    0.0113   0.2996    0.0113
```

**A test of independence.** Does satisfaction (rating $\ge4$) depend on the channel?

```python
df["satisfied"] = df["satisfaction"] >= 4
table = pd.crosstab(df["channel"], df["satisfied"])
chi2, p, dof, expected = stats.chi2_contingency(table)
cramer_v = np.sqrt(chi2 / (table.values.sum() * (min(table.shape) - 1)))
print(table, f"\nchi-squared = {chi2:.2f}, dof = {dof}, p = {p:.1e}, Cramér's V = {cramer_v:.2f}", sep="")
```
<!--output-->
```text
satisfied  False  True 
channel                
Shop           5    109
Social        51     87
Website       45    103
chi-squared = 38.40, dof = 2, p = 4.6e-09, Cramér's V = 0.31
```

> **Your turn.** Do the three gaps remain significant after the Holm correction? Which one matters most in practice (look at $d$ and the interval)? Why can we not conclude that the channel *causes* the difference in satisfaction (reminder: the shop has no delivery time)?

### Application 3.5 — Power, stopping early and multiple testing

*Section 3.5 of the book.*

**Step 1: the p-value under $H_0$ is uniform.**

```python
rng = np.random.default_rng(1)
p0 = np.array([stats.ttest_ind(rng.normal(0, 1, 30), rng.normal(0, 1, 30)).pvalue for _ in range(5_000)])
print("share of p < 0.05:", round((p0 < 0.05).mean(), 3), "  share of p < 0.50:", round((p0 < 0.50).mean(), 3))
print("histogram (10 bins):", np.histogram(p0, bins=10, range=(0, 1))[0])
```
<!--output-->
```text
share of p < 0.05: 0.05   share of p < 0.50: 0.489
histogram (10 bins): [493 483 487 506 476 493 535 480 538 509]
```

**Step 2: the power of the A/B test (12% versus 15%, 1,000 visitors per version)**, by the formula and then by simulation.

```python
def power(p1, p2, n, alpha=0.05):
    se = np.sqrt(p1 * (1 - p1) / n + p2 * (1 - p2) / n)
    return stats.norm.cdf(abs(p2 - p1) / se - stats.norm.ppf(1 - alpha / 2))

rng = np.random.default_rng(2)
a, b = rng.binomial(1000, 0.12, 10_000), rng.binomial(1000, 0.15, 10_000)
pp = (a + b) / 2000
z = (b - a) / 1000 / np.sqrt(pp * (1 - pp) * 2 / 1000)
print("formula:", round(power(0.12, 0.15, 1000), 3), "  simulation:", round((np.abs(z) > 1.96).mean(), 3))
n_required = next(n for n in range(100, 20_000, 50) if power(0.12, 0.15, n) >= 0.80)
print("visitors per version for 80% power:", n_required)
```
<!--output-->
```text
formula: 0.502   simulation: 0.5
visitors per version for 80% power: 2050
```

**Step 3: stopping early (*peeking*).** There is no real difference (12% on both sides). We look at the results after each batch of 100 visitors per version (20 looks in total) and stop as soon as $p<0.05$.

```python
rng = np.random.default_rng(7)
trials, looks, step = 4_000, 20, 100
a = rng.binomial(1, 0.12, (trials, looks * step)).cumsum(axis=1)[:, step - 1::step]
b = rng.binomial(1, 0.12, (trials, looks * step)).cumsum(axis=1)[:, step - 1::step]
n = step * np.arange(1, looks + 1)
pp = (a + b) / (2 * n)
z = (b - a) / n / np.sqrt(np.maximum(pp * (1 - pp) * 2 / n, 1e-12))
print("false positives with a single final look:", round((np.abs(z[:, -1]) > 1.96).mean(), 3))
print("false positives when stopping at the first p < 0.05:", round((np.abs(z) > 1.96).any(axis=1).mean(), 3))
```
<!--output-->
```text
false positives with a single final look: 0.054
false positives when stopping at the first p < 0.05: 0.24
```

**Step 4: multiple testing.** One hundred comparisons, ten of them with a real effect ($d=1$), 40 observations per group.

```python
rng = np.random.default_rng(5)
real = np.array([True] * 10 + [False] * 90)
p = np.array([stats.ttest_ind(rng.normal(float(v), 1, 40), rng.normal(0, 1, 40)).pvalue for v in real])
order = np.argsort(p); ranks = np.arange(1, 101)
holm = np.zeros(100, bool); holm[order[np.cumprod(p[order] < 0.05 / (101 - ranks)).astype(bool)]] = True
ok = p[order] <= ranks / 100 * 0.05
bh = np.zeros(100, bool)
if ok.any():
    bh[order[: np.max(np.where(ok)[0]) + 1]] = True
for name, r in [("no correction", p < 0.05), ("Bonferroni", p < 0.05 / 100), ("Holm", holm), ("Benjamini-Hochberg", bh)]:
    print(f"{name:20s} discoveries = {r.sum():>2}   true = {(r & real).sum():>2}   false = {(r & ~real).sum():>2}")
```
<!--output-->
```text
no correction        discoveries = 12   true =  9   false =  3
Bonferroni           discoveries =  7   true =  7   false =  0
Holm                 discoveries =  7   true =  7   false =  0
Benjamini-Hochberg   discoveries =  9   true =  9   false =  0
```

> **Your turn.** How many looks does it take for the false positive rate to exceed 20%? What happens to Benjamini-Hochberg if you raise the number of real effects to 30?

### Application 3.6 — Stratifying and weighting

*Section 3.6 of the book.*

**Step 1: the gain from stratification.** A database of 10,000 customers in three channels (4,000, 3,500 and 2,500); we estimate average spending with 200 customers, either at random or by proportional strata.

```python
rng = np.random.default_rng(50)
sizes = {"Social": 4000, "Website": 3500, "Shop": 2500}
base = {"Social": 3.7, "Website": 3.9, "Shop": 4.1}
strata = {c: np.exp(rng.normal(base[c], 0.55, size=n)) for c, n in sizes.items()}
pop = np.concatenate(list(strata.values())); N = len(pop)
n_h = {c: round(200 * n / N) for c, n in sizes.items()}          # 80, 70, 50
srs, strat = [], []
for _ in range(5_000):
    srs.append(rng.choice(pop, 200, replace=False).mean())
    strat.append(sum(sizes[c] / N * rng.choice(strata[c], n_h[c], replace=False).mean() for c in sizes))
print("true mean:", round(pop.mean(), 2))
print("SRS        : standard error =", round(np.std(srs), 2), "\nstratified : standard error =", round(np.std(strat), 2))
```
<!--output-->
```text
true mean: 56.4
SRS        : standard error = 2.46 
stratified : standard error = 2.36
```

**Step 2: correct an unbalanced sample.** Among 300 replies to a questionnaire, 150 come from Social, 120 from the website and 30 from the shop, whereas the customer base is split 40%, 35% and 25%. The satisfaction rates by channel are 63%, 70% and 96%.

```python
rate = pd.Series({"Social": 0.63, "Website": 0.70, "Shop": 0.96})
replies = pd.Series({"Social": 150, "Website": 120, "Shop": 30})
population = pd.Series({"Social": 0.40, "Website": 0.35, "Shop": 0.25})
weights = population / (replies / replies.sum())
print("weights:", weights.round(2).to_dict())
print("naive mean:", round((replies * rate).sum() / replies.sum(), 3),
      "  weighted:", round((replies * weights * rate).sum() / (replies * weights).sum(), 3))
```
<!--output-->
```text
weights: {'Social': 0.8, 'Website': 0.87, 'Shop': 2.5}
naive mean: 0.691   weighted: 0.737
```

> **Your turn.** What happens to the standard error of the stratified estimator if you survey the **same number** of customers in each stratum (equal allocation)? Why can weighting not correct a nonresponse bias *within* a channel?

### Application 3.7 — Tests without assuming a distribution: ranks and permutations

*Section 3.7 of the book.*

**Step 1: Welch or Mann-Whitney?** Two small groups, one of which contains an extreme value.

```python
ga = np.array([12, 15, 14, 10, 13, 40]); gb = np.array([9, 8, 11, 10, 7, 12])
print("Welch:", round(stats.ttest_ind(ga, gb, equal_var=False).pvalue, 3),
      "  Mann-Whitney:", round(stats.mannwhitneyu(ga, gb).pvalue, 3))
```
<!--output-->
```text
Welch: 0.15   Mann-Whitney: 0.02
```

**Step 2: a permutation test on the median**, a statistic for which there is no simple formula (shop versus Social).

```python
rng = np.random.default_rng(12)
shop = df.loc[df["channel"] == "Shop", "amount"].to_numpy()
social = df.loc[df["channel"] == "Social", "amount"].to_numpy()
values, n_shop = np.concatenate([shop, social]), len(shop)
obs = np.median(shop) - np.median(social)
diffs = np.empty(20_000)
for k in range(20_000):
    shuffled = rng.permutation(values)
    diffs[k] = np.median(shuffled[:n_shop]) - np.median(shuffled[n_shop:])
print("observed difference of medians: $" + str(round(obs, 2)))
print("permutation p-value:", (np.sum(np.abs(diffs) >= abs(obs)) + 1) / (len(diffs) + 1))
```
<!--output-->
```text
observed difference of medians: $23.35
permutation p-value: 4.999750012499375e-05
```

**Step 3: normality, channel by channel.**

```python
for c, g in df.groupby("channel"):
    print(f"{c:8s} Shapiro (amount) p = {stats.shapiro(g['amount']).pvalue:.1e}   Shapiro (log) p = {stats.shapiro(np.log(g['amount'])).pvalue:.3f}")
```
<!--output-->
```text
Shop     Shapiro (amount) p = 4.0e-07   Shapiro (log) p = 0.301
Social   Shapiro (amount) p = 5.9e-09   Shapiro (log) p = 0.710
Website  Shapiro (amount) p = 2.0e-13   Shapiro (log) p = 0.243
```

> **Your turn.** Does the conclusion of the permutation test on the median differ from that of Welch's test on the mean? Why can the p-value never be exactly zero?

## Exercises

### Exercise 3.1 ⭐ — Summarizing eight orders (section 3.1)

Eight orders in dollars: $12,\,15,\,15,\,18,\,20,\,22,\,25,\,60$. Compute the mean, the median, the mode, the standard deviation (with $n-1$) and the interquartile range. Which measure of location is the most representative, and why?

### Exercise 3.2 ⭐ — The unbiased variance (section 3.2)

A sample of 5 delivery times: $4,\,8,\,6,\,5,\,7$ days. Compute the variance dividing by $n$, then by $n-1$. Which one should you use to estimate the variance of **all** delivery times?

### Exercise 3.3 ⭐⭐ — Maximum likelihood of an arrival rate (section 3.2)

The number of orders per hour was recorded 8 times: $2,\,3,\,1,\,4,\,0,\,3,\,2,\,5$. We model it with a Poisson$(\lambda)$ distribution. (a) Write the log-likelihood and find $\hat\lambda$ by differentiating. (b) With this estimate, what is the probability of receiving no orders in an hour?

### Exercise 3.4 ⭐ — Confidence interval of a mean (section 3.3)

On $n=36$ orders: $\bar x=52$ dollars, $s=12$ dollars. Give a 95% confidence interval of the mean, then a 99% one. What does the "95%" mean?

### Exercise 3.5 ⭐⭐ — Confidence interval of a proportion (section 3.3)

A questionnaire sent to 60 customers gives 18 "very satisfied". Compute the 95% CI of the true proportion with the Wald method and with the Wilson method. Why are they different?

### Exercise 3.6 ⭐⭐ — Does the carrier keep its promise? (section 3.4)

The carrier promises an average delivery time of 3 days. On 25 parcels, we measure an average of 3.6 days with a standard deviation of 1.5 days. (a) Test $H_0:\mu=3$ against $H_1:\mu\neq3$ at 5%. (b) What does a one-sided test $H_1:\mu>3$ change? (c) Can we say that the carrier keeps its promise?

### Exercise 3.7 ⭐⭐ — An A/B test (sections 3.4 and 3.5)

Version A: 45 purchases from 500 visitors. Version B: 66 purchases from 500 visitors. (a) Is B better, at 5%? (b) Give a CI of the difference. (c) What was the power of this test if the true gap is the one observed?

### Exercise 3.8 ⭐⭐ — Does a promo code have an effect? (section 3.4)

Of 100 customers who received a promo code, 30 made a purchase; of 100 customers without a code, 45 made a purchase. Does the code have an effect? Build the table, compute the expected counts and the chi-squared test. Compare with the two-proportion test.

### Exercise 3.9 ⭐⭐⭐ — Sizing an experiment (section 3.5)

The current conversion rate is 20%. The owner wants to detect a rise to 24% with 80% power and $\alpha=5\%$. (a) How many visitors per version? (b) And to detect 22%? (c) Explain the ratio between the two results.

### Exercise 3.10 ⭐⭐⭐ — Multiple testing (section 3.5)

An analyst tests 8 hypotheses and obtains the p-values 0.001, 0.008, 0.012, 0.030, 0.040, 0.200, 0.500 and 0.700. Which are rejected at 5% (a) without correction, (b) with Bonferroni, (c) with Holm, (d) with Benjamini-Hochberg?

### Exercise 3.11 ⭐ — Margin of error of a survey (section 3.6)

A satisfaction survey collects 625 replies drawn at random from the customer base. (a) What is the maximum 95% margin of error on a proportion? (b) How many replies are needed for a margin of ±2 points? (c) What does this margin not tell you?

### Exercise 3.12 ⭐⭐ — Mann-Whitney by hand (section 3.7)

Three orders from the website: $12,\,15,\,14$ dollars; three orders from the shop: $9,\,8,\,11$ dollars. (a) Rank the six values and compute the sum of the ranks of the first group. (b) What is the probability that an order drawn at random from the first group exceeds an order drawn from the second? (c) Among the $\binom{6}{3}=20$ possible ways of splitting the six values into two groups of three, how many give a result at least as extreme? What is the smallest two-sided p-value attainable with groups of 3?

## Solutions

### Solution 3.1

Mean: $187/8=23.375$. Sorted: $12,15,15,18,20,22,25,60$: the median is $(18+20)/2=19$. Mode: 15. Standard deviation ($n-1$): see the code (≈ 15.4). The quartiles (NumPy's method) give an IQR of 7.75. The **median** (19) is the most representative: the mean (23.4) is pulled upward by the \$60 order (an extreme value), more than twice as large as any other.

```python
import numpy as np
from scipy import stats
x = np.array([12, 15, 15, 18, 20, 22, 25, 60])
print("mean:", x.mean(), " median:", np.median(x), " mode:", stats.mode(x).mode)
print("standard deviation (n-1):", round(x.std(ddof=1), 2))
print("IQR:", np.percentile(x, 75) - np.percentile(x, 25))
```
<!--output-->
```text
mean: 23.375  median: 19.0  mode: 15
standard deviation (n-1): 15.38
IQR: 7.75
```

### Solution 3.2

$\bar x=6$; deviations: $-2,2,0,-1,1$; squares: $4,4,0,1,1$; sum $=10$. Dividing by $n$: $10/5=2$. Dividing by $n-1$: $10/4=2.5$. To estimate the variance of the **population**, use $n-1$ (the unbiased estimator, 3.2.3).

```python
d = np.array([4, 8, 6, 5, 7])
print("var (n)   :", d.var(ddof=0), "   var (n-1) :", d.var(ddof=1))
```
<!--output-->
```text
var (n)   : 2.0    var (n-1) : 2.5
```

### Solution 3.3

(a) $\ell(\lambda)=\sum_i\bigl(-\lambda+x_i\ln\lambda-\ln x_i!\bigr)=-n\lambda+\ln\lambda\sum x_i-\sum\ln x_i!$. $\ell'(\lambda)=-n+\dfrac{\sum x_i}{\lambda}=0\Rightarrow\hat\lambda=\bar x=\dfrac{20}8=2.5$ (it is a maximum because $\ell''=-\sum x_i/\lambda^2<0$). (b) $P(N=0)=e^{-2.5}\approx0.082$.

```python
x = np.array([2, 3, 1, 4, 0, 3, 2, 5])
lam = x.mean()
print("lambda hat =", lam, "  P(0 orders) =", round(np.exp(-lam), 4))
grid = np.linspace(0.5, 6, 1101)
print("maximum on a grid:", round(grid[np.argmax([stats.poisson.logpmf(x, g).sum() for g in grid])], 2))
```
<!--output-->
```text
lambda hat = 2.5   P(0 orders) = 0.0821
maximum on a grid: 2.5
```

### Solution 3.4

Standard error: $12/\sqrt{36}=2$. Student's critical value with 35 degrees of freedom: 2.030 (95%) and 2.724 (99%). 95% CI: $52\pm2.030\times2=[47.9,\,56.1]$. 99% CI: $52\pm2.724\times2=[46.6,\,57.4]$ (wider: more confidence costs precision). "95%": if we repeated the survey many times, about 95% of the intervals built this way would contain the true mean.

```python
n, xbar, s = 36, 52, 12
se = s / np.sqrt(n)
for level in (0.95, 0.99):
    t = stats.t.ppf(1 - (1 - level) / 2, n - 1)
    print(f"{level:.0%}: t = {t:.3f}   CI = [{xbar - t * se:.1f}, {xbar + t * se:.1f}]")
```
<!--output-->
```text
95%: t = 2.030   CI = [47.9, 56.1]
99%: t = 2.724   CI = [46.6, 57.4]
```

### Solution 3.5

$\hat p=18/60=0.30$. Wald: standard error $\sqrt{0.3\times0.7/60}=0.0592$, CI $0.30\pm0.116=[0.184,\,0.416]$. Wilson (see the code) gives about $[0.199,\,0.425]$: shifted slightly toward the center and extending further on the right. Wilson is more reliable because it takes into account that the standard error depends on $p$ itself, hence better coverage for modest $n$.

```python
k, n = 18, 60
p = k / n
d = 1.96 * np.sqrt(p * (1 - p) / n)
print(f"Wald  : [{p - d:.3f}, {p + d:.3f}]")
w = stats.binomtest(k, n).proportion_ci(confidence_level=0.95, method="wilson")
print(f"Wilson: [{w.low:.3f}, {w.high:.3f}]")
```
<!--output-->
```text
Wald  : [0.184, 0.416]
Wilson: [0.199, 0.425]
```

### Solution 3.6

(a) $t=\dfrac{3.6-3}{1.5/\sqrt{25}}=\dfrac{0.6}{0.3}=2.0$ with 24 degrees of freedom. Two-sided critical value at 5%: 2.064. Since $2.0<2.064$ (and $p\approx0.057$), we narrowly **fail to reject** $H_0$. (b) One-sided, $p\approx0.028<0.05$: we reject. But you may choose the direction of the test only **before** seeing the data, and only if you truly care about an overrun alone; deciding afterward would be cheating. (c) Honestly, the data are **borderline**: the estimated average delay is 0.6 days, and the 95% CI ($3.6\pm2.064\times0.3=[2.98,\,4.22]$) only just includes 3. We can claim neither that the promise is kept nor that it is not; more parcels are needed.

```python
n, xbar, s, mu0 = 25, 3.6, 1.5, 3
t = (xbar - mu0) / (s / np.sqrt(n))
print("t =", t, "  two-sided p =", round(2 * stats.t.sf(t, n - 1), 4), "  one-sided p =", round(stats.t.sf(t, n - 1), 4))
tc = stats.t.ppf(0.975, n - 1)
print(f"95% CI: [{xbar - tc * s / np.sqrt(n):.2f}, {xbar + tc * s / np.sqrt(n):.2f}]")
```
<!--output-->
```text
t = 2.0000000000000004   two-sided p = 0.0569   one-sided p = 0.0285
95% CI: [2.98, 4.22]
```

### Solution 3.7

(a) $\hat p_A=0.09$, $\hat p_B=0.132$, $\hat p=\frac{111}{1000}=0.111$. $z=\dfrac{0.042}{\sqrt{0.111\times0.889\times(2/500)}}=\dfrac{0.042}{0.01987}\approx2.11$, $p\approx0.035$: significant at 5%. (b) Unpooled standard error $\approx0.0198$, so CI $=0.042\pm0.039=[0.003,\,0.081]$: the gap is positive, but very imprecise (from 0.3 to 8 points!). (c) Power, if the true gap is the one observed, is about 56%: the experiment was undersized (see the code).

```python
kA, kB, n = 45, 66, 500
pA, pB = kA / n, kB / n
pp = (kA + kB) / (2 * n)
z = (pB - pA) / np.sqrt(pp * (1 - pp) * 2 / n)
print("z =", round(z, 3), "  p =", round(2 * stats.norm.sf(z), 4))
se = np.sqrt(pA * (1 - pA) / n + pB * (1 - pB) / n)
print(f"95% CI of the difference: [{pB - pA - 1.96 * se:.4f}, {pB - pA + 1.96 * se:.4f}]")
print("power:", round(stats.norm.cdf((pB - pA) / se - 1.96), 3))
```
<!--output-->
```text
z = 2.114   p = 0.0345
95% CI of the difference: [0.0031, 0.0809]
power: 0.563
```

### Solution 3.8

Table: promo code: 30 purchases, 70 none; no code: 45 purchases, 55 none. Totals: columns 75 and 125; rows 100 and 100. Expected counts (under independence): purchases $100\times75/200=37.5$ in each row; non-purchases $62.5$. Each cell differs from its expected count by $7.5$, so $\chi^2=\sum\frac{(O-E)^2}{E}=2\times\dfrac{7.5^2}{37.5}+2\times\dfrac{7.5^2}{62.5}=3.0+1.8=4.8$ (without continuity correction), 1 degree of freedom, $p\approx0.029$ (0.041 with the Yates correction, which is more cautious). **Careful: the promo code is associated with *fewer* purchases** (30% versus 45%): the test signals a difference, not its direction. (And the two-proportion test gives $z^2=\chi^2$: the same $p$.)

```python
from scipy.stats import chi2_contingency
tab = np.array([[30, 70], [45, 55]])
chi2, p, dof, expected = chi2_contingency(tab, correction=False)
print("expected:\n", expected)
print("chi-squared =", round(chi2, 3), " p =", round(p, 4), " (with Yates correction:", round(chi2_contingency(tab)[1], 4), ")")
pp = 75 / 200
z = (0.45 - 0.30) / np.sqrt(pp * (1 - pp) * 2 / 100)
print("z =", round(z, 3), " z^2 =", round(z**2, 3), " p =", round(2 * stats.norm.sf(abs(z)), 4))
```
<!--output-->
```text
expected:
 [[37.5 62.5]
 [37.5 62.5]]
chi-squared = 4.8  p = 0.0285  (with Yates correction: 0.0409 )
z = 2.191  z^2 = 4.8  p = 0.0285
```

### Solution 3.9

(a) $n=\dfrac{(1.96+0.8416)^2\,[0.2\times0.8+0.24\times0.76]}{0.04^2}\approx1{,}680$ per version. (b) For 22%, the effect is half as large: $n\approx6{,}500$. (c) Dividing the effect by 2 multiplies $n$ by **about 4**: $n\propto1/\text{effect}^2$.

```python
za, zb = stats.norm.ppf(0.975), stats.norm.ppf(0.80)
def n_group(p1, p2):
    return (za + zb) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p2 - p1) ** 2
print("20 -> 24%:", int(np.ceil(n_group(0.20, 0.24))), "  20 -> 22%:", int(np.ceil(n_group(0.20, 0.22))))
print("ratio:", round(n_group(0.20, 0.22) / n_group(0.20, 0.24), 2))
```
<!--output-->
```text
20 -> 24%: 1680   20 -> 22%: 6507
ratio: 3.87
```

### Solution 3.10

(a) Without correction: $p<0.05$ for the first 5. (b) Bonferroni: threshold $0.05/8=0.00625$: only 0.001 is rejected. (c) Holm: thresholds $0.05/8=0.00625$, $0.05/7=0.00714$, $0.05/6=0.00833$, …: $0.001<0.00625$ ✓; $0.008>0.00714$ ✗: we stop. A single rejection, like Bonferroni. (d) BH: thresholds $\frac k8\times0.05$: $0.00625;\ 0.0125;\ 0.01875;\ 0.025;\ 0.03125;\dots$; $p_{(1)}=0.001\le0.00625$ ✓, $p_{(2)}=0.008\le0.0125$ ✓, $p_{(3)}=0.012\le0.01875$ ✓, $p_{(4)}=0.030>0.025$ ✗, $p_{(5)}=0.040>0.03125$ ✗. The largest $k$ that works is 3: the first **three** are rejected.

```python
p = np.array([0.001, 0.008, 0.012, 0.030, 0.040, 0.200, 0.500, 0.700])
m = len(p)
print("no correction     :", int((p < 0.05).sum()), "rejected")
print("Bonferroni        :", int((p < 0.05 / m).sum()), "rejected")
rank = np.arange(1, m + 1)
holm = np.cumprod(p < 0.05 / (m - rank + 1))     # stop at the first failure
print("Holm              :", int(holm.sum()), "rejected")
ok = p <= rank / m * 0.05
print("Benjamini-Hochberg:", int(np.max(np.where(ok)[0]) + 1) if ok.any() else 0, "rejected")
```
<!--output-->
```text
no correction     : 5 rejected
Bonferroni        : 1 rejected
Holm              : 1 rejected
Benjamini-Hochberg: 3 rejected
```

### Solution 3.11

(a) $1.96\sqrt{0.25/625}=1.96\times0.02=0.0392$: about **±3.9 points**. (b) $n\ge(1.96/0.02)^2\times0.25\approx2{,}401$ replies. (c) This margin covers only the **sampling error**; it says nothing about selection bias or nonresponse (3.6.1), which are often larger.

```python
print("margin for n = 625:", round(1.96 * np.sqrt(0.25 / 625) * 100, 2), "points")
print("n for ±2 points   :", int(np.ceil((1.96 / 0.02) ** 2 * 0.25)))
```
<!--output-->
```text
margin for n = 625: 3.92 points
n for ±2 points   : 2401
```

### Solution 3.12

(a) Sorted values: $8,9,11,12,14,15$; ranks $1$ to $6$. The first group ($12,15,14$) holds ranks $4,6,5$: sum $=15$. (b) Every order in the first group exceeds every order in the second: $U=9$ out of $3\times3=9$ pairs, so the probability is $1$. (c) Only one split puts the first group right at the top, and only one other puts it right at the bottom: **2** splits out of 20 are as extreme (in either direction), hence an exact two-sided p-value of $2/20=0.10$. With groups of 3, the smallest possible p-value is therefore 0.10: **no test of this kind can reject at 5%**, even with perfect separation. Small samples lack power by their very structure.

```python
A, B = np.array([12, 15, 14]), np.array([9, 8, 11])
print("sum of the ranks of group A:", stats.rankdata(np.concatenate([A, B]))[:3].sum())
print("exact Mann-Whitney p:", stats.mannwhitneyu(A, B, method="exact").pvalue)
```
<!--output-->
```text
sum of the ranks of group A: 15.0
exact Mann-Whitney p: 0.1
```


---

# Chapter 4: Programming — exercises and applications

> 🧭 This workbook chapter goes with chapter 4 of the book (Python, R, algorithms, NumPy and pandas, charts, objects and tests, complexity). It contains **eight guided applications** (small, realistic programs, built step by step) and **fourteen solved exercises**. The data are the book's: `data/orders.csv` (400 orders). Try by hand first, then check with code, and only then read the solution.

## Setup

Almost all the applications and exercises use the orders table, extended with two **simulated** columns (a date and a customer number), exactly as in 4.4.5 of the book. Here is the setup, to be run once:

```python
import numpy as np
import pandas as pd

df = pd.read_csv("data/orders.csv")
rng = np.random.default_rng(7)
days = rng.integers(0, 140, size=len(df))                   # one day drawn out of 140 (= 20 weeks)
df["date"] = pd.Timestamp("2026-01-05") + pd.to_timedelta(days, unit="D")
df["customer_id"] = rng.integers(1, 121, size=len(df))      # customers numbered from 1 to 120
df = df.sort_values("date").reset_index(drop=True)
df.insert(0, "order_id", np.arange(1, len(df) + 1))
df["week"] = df["date"].dt.to_period("W").dt.start_time     # the Monday of each order's week
print(df.shape, f"| total revenue: ${df['amount'].sum():,.1f}")
```
<!--output-->
```text
(400, 8) | total revenue: $24,098.3
```

## Applications

### Application 4.1 — The complete receipt (section 4.1.10)

**Goal.** Write a program that prints a cash register receipt. The rules: catalog prices are before tax; a **10% loyalty discount** applies if the subtotal before tax exceeds \$100; the **19% tax** applies to the amount after the discount; the receipt shows each line, the subtotal, the discount, the tax and the total with tax.

**The calculation by hand first**, for the cart "2 bowls, 1 tray, 3 candles" (prices before tax: bowl 12.5; tray 45; candle 15.9): subtotal $25+45+47.7=117.70$ dollars; discount \$11.77; net \$105.93; tax \$20.13; total with tax \$126.06. These are the values the program will have to reproduce.

**Step 1: the calculation rules**, as small functions:

```python
CATALOG = {"bowl": 12.5, "cup": 8.0, "tray": 45.0, "candle": 15.9}
TAX, DISCOUNT_THRESHOLD, DISCOUNT_RATE = 0.19, 100, 0.10

def subtotal(cart):
    """cart: list of (product, quantity) pairs."""
    return sum(CATALOG[name] * qty for name, qty in cart)

def discount(before_tax):
    return before_tax * DISCOUNT_RATE if before_tax > DISCOUNT_THRESHOLD else 0.0
```

**Step 2: the receipt.** The `receipt` function computes the amounts with the two previous functions, then lays everything out with f-strings (`:<8` aligns to the left, `:>8.2f` aligns to the right with 2 decimals). It returns the text **and** the total, which makes it testable:

```python
def receipt(cart):
    before_tax = subtotal(cart)
    d = discount(before_tax)
    net = before_tax - d
    tax = net * TAX
    lines = ["=== THE SHOP ==="]
    for name, qty in cart:
        lines.append(f"{qty} x {name:<8} {CATALOG[name]:>6.2f}  {qty * CATALOG[name]:>8.2f}")
    lines.append(f"{'Subtotal before tax':<20}{before_tax:>8.2f}")
    lines.append(f"{'Loyalty discount':<20}{-d:>8.2f}")
    lines.append(f"{'Tax 19%':<20}{tax:>8.2f}")
    lines.append(f"{'TOTAL WITH TAX':<20}{net + tax:>8.2f}")
    return "\n".join(lines), round(net + tax, 2)

text, total = receipt([("bowl", 2), ("tray", 1), ("candle", 3)])
print(text)
```
<!--output-->
```text
=== THE SHOP ===
2 x bowl      12.50     25.00
1 x tray      45.00     45.00
3 x candle    15.90     47.70
Subtotal before tax   117.70
Loyalty discount      -11.77
Tax 19%                20.13
TOTAL WITH TAX        126.06
```

**Step 3: tests at the limits.** An `assert` says nothing when the condition is true and stops the program otherwise:

```python
assert discount(100) == 0.0                        # right at the threshold: no discount (the condition is ">")
assert receipt([("cup", 2)])[1] == 19.04           # 2 cups: 16.00 before tax, tax 3.04
assert receipt([])[1] == 0.0                       # empty cart
assert receipt([("bowl", 2), ("tray", 1), ("candle", 3)])[1] == 126.06
print("all tests pass")
```
<!--output-->
```text
all tests pass
```

**Reading the result.** The receipt matches the values worked out by hand: 117.70, 11.77, 20.13 and 126.06. The three questions that extend this application (a product missing from the catalog, a friendly message, a promo code) are exercises 4.2 and 4.3.

### Application 4.2 — The receipt in R (section 4.2)

**Goal.** Redo the subtotal and receipt calculation of application 4.1 **in R**, with a named vector playing the role of the dictionary, and check that both languages give the same numbers.

```r
catalog <- c(bowl = 12.5, cup = 8.0, tray = 45.0, candle = 15.9)
cart    <- c(bowl = 2, tray = 1, candle = 3)

subtotal <- sum(catalog[names(cart)] * cart)             # the prices of the products in the cart, times the quantities
discount <- if (subtotal > 100) 0.10 * subtotal else 0
net <- subtotal - discount
c(before_tax = subtotal, discount = discount, tax = 0.19 * net, with_tax = 1.19 * net)
```
<!--output-->
```text
before_tax   discount        tax   with_tax 
  117.7000    11.7700    20.1267   126.0567 
```

**Reading the result.** We find \$117.70 for the subtotal, \$11.77 for the discount, \$20.13 for the tax and \$126.06 for the total with tax (up to rounding): the same receipt as in Python, in four lines thanks to vectorization.

### Application 4.3 — A queue at the packing workshop (section 4.3.3)

**Goal.** Simulate the wait of orders in front of **a single** packer. Five orders arrive at minutes 0, 1, 2, 10 and 11; packing an order takes 4 minutes; orders are processed in order of arrival.

**By hand:**

| Order | Arrival | Packing starts | Wait |
|---|---|---|---|
| 1 | 0 | 0 | 0 |
| 2 | 1 | 4 (order 1 finishes at 4) | 3 |
| 3 | 2 | 8 | 6 |
| 4 | 10 | 12 (order 3 finishes at 12) | 2 |
| 5 | 11 | 16 | 5 |

Average wait: $(0+3+6+2+5)/5=3.2$ minutes. The program uses a **queue** (`deque`) and remembers the moment when the packer will be free:

```python
from collections import deque

def simulate_queue(arrivals, duration):
    free_at, waits = 0, []
    queue = deque(arrivals)                # the waiting orders, in sequence
    while queue:
        arrival = queue.popleft()          # first come, first served
        start = max(arrival, free_at)      # we start when the order is there AND the packer is free
        waits.append(start - arrival)
        free_at = start + duration
    return waits

waits = simulate_queue([0, 1, 2, 10, 11], duration=4)
print("waits:", waits, "| average:", sum(waits) / len(waits))
```
<!--output-->
```text
waits: [0, 3, 6, 2, 5] | average: 3.2
```

**Reading the result.** The program finds the waits `[0, 3, 6, 2, 5]` and the 3.2-minute average. This mini-simulation is the first step toward **queueing theory** (the Poisson process and the exponential distribution of chapter 2). Exercise 4.6 extends it with two packers.

### Application 4.4 — The free-delivery threshold (section 4.3.5)

**Goal.** The owner wants to offer free delivery above a threshold such that about **30%** of orders qualify. A sorted list and binary search answer the question "what share of orders is above $s$ dollars?". The `bisect` module contains a ready-made binary search: `bisect_left(sorted_list, s)` gives the number of amounts **strictly below** $s$.

```python
import bisect

sorted_amounts = sorted(df["amount"])

def share_above(threshold):
    return 1 - bisect.bisect_left(sorted_amounts, threshold) / len(sorted_amounts)

for threshold in (50, 60, 70, 80, 90, 100):
    print(f"threshold ${threshold:<3d}: {share_above(threshold):6.1%} of orders qualify")
print(f"70% quantile (numpy): ${np.quantile(df['amount'], 0.70):.1f}")
```
<!--output-->
```text
threshold $50 :  51.2% of orders qualify
threshold $60 :  41.0% of orders qualify
threshold $70 :  29.2% of orders qualify
threshold $80 :  21.8% of orders qualify
threshold $90 :  17.2% of orders qualify
threshold $100:  13.0% of orders qualify
70% quantile (numpy): $68.9
```

**Reading the result.** A threshold of **\$70** covers 29.2% of orders, close to the 30% target; the 70% quantile computed by NumPy (\$68.9) points to the same place, since by definition 30% of orders are above it. With a search algorithm, we have recovered what the quantiles of 3.1.3 gave directly: a good way to understand what "quantile" means, *the position in the sorted list*.

### Application 4.5 — The owner's weekly report (section 4.4.13)

**Goal.** Produce, for a given week, the report the owner reads every Monday. First, the **weekly dashboard**: one row per week, with a moving average over four weeks to smooth out the bumps.

```python
weekly = df.groupby("week").agg(
    orders=("amount", "count"),
    revenue=("amount", "sum"),
    average_order=("amount", "mean"),
    social_share=("channel", lambda s: (s == "Social").mean()),     # mean of a mask = proportion
).round(2)
weekly["smoothed"] = weekly["revenue"].rolling(4).mean().round(1)
print(weekly.head(4))
print(weekly.tail(2))
```
<!--output-->
```text
            orders  revenue  average_order  social_share  smoothed
week                                                              
2026-01-05      20   1082.4          54.12          0.25       NaN
2026-01-12      19   1083.0          57.00          0.53       NaN
2026-01-19      18   1403.0          77.94          0.22       NaN
2026-01-26      20    750.7          37.54          0.40    1079.8
            orders  revenue  average_order  social_share  smoothed
week                                                              
2026-05-11      23   1306.3          56.80          0.39    1225.5
2026-05-18      27   1585.4          58.72          0.37    1433.7
```

Next, a first function that **computes** a week's figures, and a second one that **formats** them (separating calculation from presentation makes each one easier to test):

```python
def week_figures(df, start):
    start = pd.Timestamp(start)
    this_week = df[df["week"] == start]
    previous = df[df["week"] == start - pd.Timedelta(weeks=1)]
    return {"start": start, "n": len(this_week),
            "revenue": this_week["amount"].sum(), "previous_revenue": previous["amount"].sum(),
            "average_order": this_week["amount"].mean(), "rating": this_week["satisfaction"].mean(),
            "by_channel": this_week.groupby("channel")["amount"].sum().sort_values(ascending=False),
            "top": this_week.groupby("customer_id")["amount"].sum().nlargest(3)}

```

Then the second one, which does the formatting (and the cross-check against the weekly table):

```python
def weekly_report(df, start):
    f = week_figures(df, start)
    if f["n"] == 0:
        return f"No orders in the week of {f['start']:%Y-%m-%d}."
    revenue_line = f"  revenue: ${f['revenue']:,.2f}"
    if f["previous_revenue"] > 0:
        revenue_line += f"  ({(f['revenue'] / f['previous_revenue'] - 1) * 100:+.1f}% vs previous week)"
    return "\n".join([f"Week of {f['start']:%Y-%m-%d}",
                      f"  orders: {f['n']}   |   average order value: ${f['average_order']:.2f}", revenue_line,
                      "  by channel: " + ", ".join(f"{k} ${v:.0f}" for k, v in f["by_channel"].items()),
                      "  best customers: " + ", ".join(f"no. {i} (${v:.0f})" for i, v in f["top"].items()),
                      f"  average satisfaction: {f['rating']:.2f}/5" + ("   ⚠ keep an eye on it" if f["rating"] < 3.5 else "")])

print(weekly_report(df, "2026-03-02"))
print(weekly_report(df, "2025-01-06"))         # a week with no data
print(weekly.loc["2026-03-02", ["orders", "revenue"]].tolist())     # cross-check against the weekly table
```
<!--output-->
```text
Week of 2026-03-02
  orders: 23   |   average order value: $72.96
  revenue: $1,678.00  (+59.4% vs previous week)
  by channel: Website $707, Shop $502, Social $469
  best customers: no. 42 ($189), no. 7 ($170), no. 83 ($160)
  average satisfaction: 3.78/5
No orders in the week of 2025-01-06.
[23.0, 1678.0]
```

**Reading the result.** The final cross-check confirms that the report and the weekly table say the same thing (23 orders and \$1,678 for the week of March 2). This small program uses almost the whole chapter: filtering, `groupby`, sorting, dates, formatting. Above all, it is **reusable**: the following week, you change the date and get the new report without redoing anything.

### Application 4.6 — The owner's dashboard (section 4.5.7)

**Goal.** A **function** that produces in one go the figure the owner attaches to her report: smoothed revenue line, share of each channel, breakdown of ratings. Each panel has a **title that states its conclusion, computed from the data**: if the figures change, the title stays true.

Graphic setup: a palette (the same family of colors throughout the book) and a quiet style.

```python
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
COLORS = {"Social": BLUE, "Website": ORANGE, "Shop": AQUA}
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e1e0d9", "grid.linewidth": 0.6, "axes.titlesize": 11})
```

The figures for the three panels are computed first (pure analysis, no drawing):

```python
def summaries(df):
    revenue = df.groupby("week")["amount"].sum()
    return {"revenue": revenue, "smoothed": revenue.rolling(4).mean().dropna(),
            "by_channel": df.groupby("channel")["amount"].sum().sort_values(),
            "ratings": df["satisfaction"].value_counts().sort_index()}
```

Each panel is then drawn by a small function that receives the axes (`ax`) to draw in. Its **title states the conclusion**, computed from the data:

```python
def revenue_panel(ax, s):
    smoothed = s["smoothed"]
    direction = "rising" if smoothed.iloc[-1] > smoothed.iloc[0] else "falling"
    ax.plot(s["revenue"].index, s["revenue"].values, color=BLUE, alpha=0.35, marker="o", ms=3)
    ax.plot(smoothed.index, smoothed.values, color=BLUE, lw=2.5)
    # with two dollar signs, write \\$: otherwise matplotlib reads what lies between them as a formula
    ax.set_title(f"Weekly revenue is {direction}: from \\${smoothed.iloc[0]:,.0f} to \\${smoothed.iloc[-1]:,.0f} (moving average)")
    ax.set_ylabel("$ per week")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))

def channel_panel(ax, by_channel):
    ax.barh(by_channel.index, by_channel.values, color=[COLORS[c] for c in by_channel.index], alpha=0.85)
    ax.set_title(f"{by_channel.index[-1]}: {by_channel.iloc[-1] / by_channel.sum():.0%} of revenue")
    ax.set_xlabel("revenue ($)")
    ax.grid(axis="y", visible=False)

def ratings_panel(ax, ratings, satisfied_share):
    ax.bar(ratings.index, ratings.values, color=[ORANGE if n <= 2 else BLUE for n in ratings.index], alpha=0.85)
    ax.set_title(f"{satisfied_share:.0%} of customers give a 4 or a 5")
    ax.set_xlabel("satisfaction rating")
    ax.set_ylabel("orders")
    ax.grid(axis="x", visible=False)
```

Finally, the function that assembles the three panels (a large one on top, two below) and saves the figure:

```python
def dashboard(df, path):
    s = summaries(df)
    fig = plt.figure(figsize=(10.5, 6.6))
    grid = fig.add_gridspec(2, 2, height_ratios=[1.15, 1], hspace=0.5, wspace=0.3)
    revenue_panel(fig.add_subplot(grid[0, :]), s)                         # top panel: the full width
    channel_panel(fig.add_subplot(grid[1, 0]), s["by_channel"])
    ratings_panel(fig.add_subplot(grid[1, 1]), s["ratings"], (df["satisfaction"] >= 4).mean())
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return s["by_channel"].index[-1], round(float(s["smoothed"].iloc[-1]), 1)

print(dashboard(df, "figures/ch04-dashboard.png"))
```
<!--output-->
```text
('Website', 1433.7)
```

![The dashboard produced by the function: three panels, each with a title that states its conclusion.](figures/ch04-dashboard.png)

**Reading the result.** Revenue is trending up (\$1,080 → \$1,434 per week as a moving average), the Website and the Shop each account for more than a third of sales, and three customers out of four are satisfied (4 or 5). That is the complete path: from raw data to tables (pandas), then to figures ready to drop into a report, in a script you can run again every week.

### Application 4.7 — The shop's module and its tests (section 4.6)

**Goal.** Build a small object-oriented module and its test suite, as in a real project. We write files from a terminal (`cat > file <<'EOF' … EOF`) and run `pytest`.

Business rules, checked **by hand** before coding: 19% tax; 2 soaps at \$20 and 1 tray at \$30 come to \$70 before tax, that is, $70\times1.19=83.30$ dollars with tax; with a 10% discount on the price before tax: \$63 before tax, that is, \$74.97 with tax; on the website, delivery costs \$7, **free** from \$100 with tax; pickup at the shop is free.

**Step 1: the discount** (the file `discounts.py`, which the module will import):

```bash
cat > discounts.py <<'EOF'
def discounted_price(price, rate):
    """Price after a discount of `rate` (0.25 for 25%)."""
    if not 0 <= rate <= 1:
        raise ValueError(f"the rate must be between 0 and 1, got {rate}")
    return price * (1 - rate)
EOF
echo "discounts.py written"
```
<!--output-->
```text
discounts.py written
```

**Step 2: the classes** `Item` (immutable and validated) and `Cart`:

```bash
cat > shop.py <<'EOF'
"""Minimal object model of the shop."""
from dataclasses import dataclass, field

from discounts import discounted_price

TAX = 0.19
FREE_SHIPPING_THRESHOLD = 100.0     # $, cart with tax
WEBSITE_SHIPPING_FEE = 7.0          # $


@dataclass(frozen=True)             # frozen: an item can no longer be changed once created
class Item:
    """An item in the catalog: a name and a price before tax ($)."""
    name: str
    price_before_tax: float

    def __post_init__(self) -> None:
        if self.price_before_tax < 0:
            raise ValueError(f"negative price for {self.name!r}: {self.price_before_tax}")

EOF
echo "item written"
```
<!--output-->
```text
item written
```

Then the **cart** (we append to the file with `>>`):

```bash
cat >> shop.py <<'EOF'


@dataclass
class Cart:
    """A cart: lines of (item, quantity)."""
    lines: list = field(default_factory=list)

    def add(self, item: Item, quantity: int = 1) -> None:
        if quantity <= 0:
            raise ValueError("the quantity must be strictly positive")
        self.lines.append((item, quantity))

    def __len__(self) -> int:           # len(cart) = total number of units
        return sum(quantity for _, quantity in self.lines)

    def total_before_tax(self) -> float:
        return sum(item.price_before_tax * quantity for item, quantity in self.lines)

    def total_with_tax(self, discount: float = 0.0) -> float:
        """Total with tax rounded to the cent, after a discount on the price before tax."""
        return round(discounted_price(self.total_before_tax(), discount) * (1 + TAX), 2)
EOF
```

**Step 3: the orders** (inheritance: the website order redefines only the shipping fee):

```bash
cat >> shop.py <<'EOF'


class Order:
    """An order placed at the shop: free pickup."""

    def __init__(self, cart: Cart) -> None:
        self.cart = cart

    def shipping_fee(self) -> float:
        return 0.0

    def amount_due(self) -> float:
        return round(self.cart.total_with_tax() + self.shipping_fee(), 2)


class WebsiteOrder(Order):
    """An order placed on the website: $7 delivery, free from $100 with tax."""

    def shipping_fee(self) -> float:
        if self.cart.total_with_tax() >= FREE_SHIPPING_THRESHOLD:
            return 0.0
        return WEBSITE_SHIPPING_FEE
EOF
echo "module written: $(wc -l < shop.py) lines"
```
<!--output-->
```text
module written: 63 lines
```

**Step 4: the tests.** Each business rule checked by hand becomes a test (the *Arrange – Act – Assert* pattern):

```bash
cat > test_shop.py <<'EOF'
import pytest

from shop import Cart, Item, Order, WebsiteOrder


@pytest.fixture
def cart():
    """The example cart: 2 soaps at $20 + 1 tray at $30."""
    c = Cart()
    c.add(Item("soap", 20.0), 2)
    c.add(Item("tray", 30.0))
    return c


def test_number_of_units(cart):
    assert len(cart) == 3


def test_total_before_tax(cart):
    assert cart.total_before_tax() == 70.0
EOF
```

```bash
cat >> test_shop.py <<'EOF'


def test_total_with_tax(cart):
    assert cart.total_with_tax() == pytest.approx(83.30)


def test_total_with_tax_and_discount(cart):
    assert cart.total_with_tax(discount=0.10) == pytest.approx(74.97)
EOF
```

```bash
cat >> test_shop.py <<'EOF'


@pytest.mark.parametrize("quantity", [0, -2])
def test_invalid_quantity(quantity):
    with pytest.raises(ValueError):
        Cart().add(Item("soap", 20.0), quantity)


def test_negative_price_rejected():
    with pytest.raises(ValueError):
        Item("gift", -1.0)


EOF
```

Finally the order tests: free pickup, paid delivery below the threshold, free delivery above it.

```bash
cat >> test_shop.py <<'EOF'


def test_shop_pickup_is_free(cart):
    assert Order(cart).amount_due() == pytest.approx(83.30)


def test_delivery_charged_below_threshold(cart):
    assert WebsiteOrder(cart).amount_due() == pytest.approx(90.30)      # 83.30 + 7


def test_delivery_free_above_threshold(cart):
    cart.add(Item("gift set", 20.0))                  # $90 before tax -> $107.10 with tax
    assert WebsiteOrder(cart).amount_due() == pytest.approx(107.10)
EOF
python -m pytest -q --color=no --tb=short -p no:cacheprovider 2>&1 | sed -E 's/ in [0-9.]+s//'
```
<!--output-->
```text
..........                                                               [100%]
10 passed
```

**Step 5: break it to see.** Let us put one zero too many in the free-delivery threshold (a plausible typo) and run the tests again: only one should turn red, the one that protects precisely this rule. Then we put the right value back.

```bash
sed -i 's/FREE_SHIPPING_THRESHOLD = 100.0/FREE_SHIPPING_THRESHOLD = 1000.0/' shop.py
python -m pytest -q --color=no --tb=no -p no:cacheprovider 2>&1 | sed -E 's/ in [0-9.]+s//' | tail -2
sed -i 's/FREE_SHIPPING_THRESHOLD = 1000.0/FREE_SHIPPING_THRESHOLD = 100.0/' shop.py
python -m pytest -q --color=no -p no:cacheprovider 2>&1 | sed -E 's/ in [0-9.]+s//' | tail -1
```
<!--output-->
```text
FAILED test_shop.py::test_delivery_free_above_threshold - assert 114.1 == 107...
1 failed, 9 passed
10 passed
```

**Step 6: test an analysis function.** The average order value by channel, tested on a small table whose answer we know by hand (Website: $(10+30)/2=20$; Shop: 50):

```bash
cat > analysis.py <<'EOF'
import pandas as pd


def average_order_by_channel(orders: pd.DataFrame) -> pd.Series:
    """Average order amount for each sales channel."""
    return orders.groupby("channel")["amount"].mean()
EOF
cat > test_analysis.py <<'EOF'
import pandas as pd
import pytest

from analysis import average_order_by_channel


def test_average_order_by_channel():
    small = pd.DataFrame({"channel": ["Website", "Website", "Shop"], "amount": [10.0, 30.0, 50.0]})
    result = average_order_by_channel(small)
    assert result["Website"] == pytest.approx(20.0)     # (10 + 30) / 2
    assert result["Shop"] == pytest.approx(50.0)        # a single order
EOF
python -m pytest -q --color=no -p no:cacheprovider 2>&1 | sed -E 's/ in [0-9.]+s//' | tail -1
```
<!--output-->
```text
11 passed
```

**Reading the result.** The tests check the values worked out by hand (83.30, 74.97, 90.30 and 107.10). All eleven tests (ten for the module, one for the analysis) pass; when we break the threshold, only one turns red ("1 failed, 9 passed"), the one that protects precisely this rule, and once the right value is back, everything is green again. In a real project, you put the code in `src/` and the tests in `tests/`, and `pytest` then finds the `test_*.py` files on its own.

### Application 4.8 — Association rules: which products are bought together? (section 4.8.7)

**Goal.** The owner would like to know which products are **often bought together**, so she can offer bundles. The catalog has 40 products. Listing every *possible* basket is out of reach ($\binom{40}{10}=847{,}660{,}528$ for 10-product baskets alone); but we only need the baskets **actually bought**: we count, basket by basket, the pairs each one contains.

The data are simulated (20,000 baskets of 2 to 5 products, plus the pair 7 + 12 bought together by 15% of customers):

```python
from collections import Counter
from itertools import combinations

rng = np.random.default_rng(21)
baskets = []
for _ in range(20_000):
    size = int(rng.integers(2, 6))                            # between 2 and 5 products
    basket = set(rng.choice(40, size=size, replace=False).tolist())
    if rng.random() < 0.15:                                   # 15% of customers buy the pair 7 + 12
        basket |= {7, 12}
    baskets.append(sorted(basket))
print(len(baskets), "baskets; example:", baskets[0])
```
<!--output-->
```text
20000 baskets; example: [7, 12, 15, 24, 29]
```

**Step 1: count the pairs and the products.**

```python
pairs, products = Counter(), Counter()
for basket in baskets:
    products.update(basket)
    pairs.update(combinations(basket, 2))                     # all the pairs IN the basket
print("pairs counted:", sum(pairs.values()))
print(pairs.most_common(3))
```
<!--output-->
```text
pairs counted: 120761
[((7, 12), 3017), ((7, 8), 395), ((5, 12), 392)]
```

**Step 2: three measures.** For a pair $(a,b)$: the **support** is the share of baskets that contain *both*; the **confidence** of $a\Rightarrow b$ is the share of baskets containing $a$ that also contain $b$; the **lift** compares this confidence with the share of $b$ among all baskets (a lift of 1 means "no link", a large lift means that $a$ and $b$ go together far more than chance would have it).

```python
n = len(baskets)

def measures(a, b):
    support = pairs[(a, b)] / n
    confidence = pairs[(a, b)] / products[a]
    lift = confidence / (products[b] / n)
    return round(support, 3), round(confidence, 3), round(lift, 2)

print("pair (7, 12):", measures(7, 12))        # support, confidence, lift
print("pair (7, 8) :", measures(7, 8))
```
<!--output-->
```text
pair (7, 12): (0.151, 0.687, 3.11)
pair (7, 8) : (0.02, 0.09, 1.0)
```

**Reading the result.** The pair $(7,12)$ clearly stands out: it is present in 15.1% of baskets (support), 68.7% of the baskets that contain product 7 also contain product 12 (confidence), and the lift is 3.11: 7 and 12 go together three times more often than chance would have it. By contrast, a pair due to chance such as $(7,8)$ has a lift of 1.0 (no link). The method is **linear** in the number of baskets: each basket of $k$ products provides $\binom k2$ pairs. This is exactly the idea behind recommendation algorithms: we count what really happened, we do not explore what could have happened.

## Exercises

> 🧭 ⭐ = direct application, ⭐⭐ = reasoning, ⭐⭐⭐ = synthesis. Exercises 4.2 and 4.3 extend application 4.1; exercises 4.13 and 4.14 go back to the optional sections 4.6 and 4.8. The solutions are at the end of the chapter.

### Exercise 4.1 ⭐ — Dictionaries and loops (section 4.1)

Five orders `(channel, amount)`: `("Website", 40)`, `("Social", 25)`, `("Website", 60)`, `("Shop", 100)`, `("Social", 35)`. Work out by hand the revenue of each channel and its share of the total. Then write the program with a dictionary and a loop, without any library.

### Exercise 4.2 ⭐⭐ — A product missing from the catalog (section 4.1.10)

Go back to the cash register program. (a) What happens with the cart `[("bowl", 2), ("vase", 1)]`? (b) Display a **friendly** message (name of the offending product and list of available products) instead of crashing. (c) Variant: ignore unknown products, compute the total with tax of the rest of the cart and list what was ignored. What total with tax do you expect by hand?

### Exercise 4.3 ⭐⭐ — A promo code (section 4.1.10)

The owner creates the code `WELCOME15` (15% off the price before tax) and the code `SCHOOL5` (5%). The rule: the promo discount **does not add up** with the loyalty discount (10% above \$100); the **better of the two** applies. An unknown code is ignored, with a message. Work out by hand the total with tax of the cart "2 bowls, 1 tray, 3 candles" with `WELCOME15`, then that of "2 cups" with the same code, and check with code.

### Exercise 4.4 ⭐ — R (section 4.2)

What share of orders is "satisfied" (rating $\geq 4$) in each channel? (a) On the ratings `5, 4, 2, 3, 5` of the example, work out the share by hand. (b) Answer for `data/orders.csv` in base R (`tapply` on a logical test), then (c) with `dplyr`, and (d) check the result with pandas.

### Exercise 4.5 ⭐ — A stack (section 4.3.3)

Reverse Polish notation (RPN) writes the operator **after** its operands: `3 4 +` means $3+4$. It is evaluated with a stack and needs no parentheses. (a) Evaluate by hand `3 4 + 2 *`, then `5 1 2 + 4 * + 3 -`. (b) Write the evaluation function. (c) The price with tax of an item at \$80 before tax with a 10% discount is written `80 1 0.1 - * 1.19 *`: compute it. (d) What should the function do when given `3 +`?

### Exercise 4.6 ⭐⭐ — A queue with two packers (section 4.3.3)

Six orders arrive at minutes 0, 1, 2, 3, 10 and 11; packing an order takes 4 minutes. Work out by hand the wait of each order (a) with **one** packer, (b) with **two**, then write the simulation. Hint: for each packer, remember the moment when they will be free; the next order goes to whoever is free **earliest** (the `heapq` module knows how to find the smallest element).

### Exercise 4.7 ⭐⭐ — A variant of binary search (section 4.3.5)

`bisect_left(items, x)` returns the **first** position where $x$ could be inserted in a sorted list. (a) Work out this position by hand for $x=2$ in `[1, 2, 2, 2, 5]`. (b) Write your own version with binary search, stating its invariant. (c) Use it to find the number of orders with a rating of 5 in the sorted `satisfaction` column, and compare with `Counter`. (d) Check your function against `bisect_left` on 1,000 random lists.

### Exercise 4.8 ⭐ — Stable sort (section 4.3.6)

Arrange the orders `("Website", 40.1)`, `("Shop", 65.8)`, `("Website", 19.6)`, `("Shop", 17.4)`, `("Social", 30.1)`, `("Website", 75.0)` **by ascending channel and then, within each channel, by descending amount**, using only calls to `sorted`. In which order should you chain the two sorts? What happens if you swap them?

### Exercise 4.9 ⭐ — NumPy and broadcasting (section 4.4)

The quantities sold over three days for (bowl, cup, tray, candle) are the rows of $Q=\begin{pmatrix}2&0&1&3\\1&1&0&0\\0&4&2&1\end{pmatrix}$, and the prices before tax are `[12.5, 8, 45, 15.9]`. (a) Work out by hand the revenue of each day. (b) A promotion takes `[0, 10%, 0, 20%]` off the prices; recompute the daily revenue **in a single line** thanks to broadcasting. (c) Which product sold best in number of units?

### Exercise 4.10 ⭐⭐ — groupby and dates (section 4.4)

Six sales: (Jan 5, Website, 30), (Jan 20, Social, 50), (Feb 2, Website, 70), (Feb 10, Website, 20), (Feb 11, Shop, 100), (Mar 1, Social, 40). (a) Draw up by hand the **month × channel** table of amounts and the monthly totals. (b) Obtain it with `pivot_table`. (c) On the 400 orders (with the `date` and `customer_id` columns simulated in 4.4.5), which month brings in the most, and which day of the week has the most orders?

### Exercise 4.11 ⭐⭐ — Joins and dormant customers (section 4.4.10)

(a) Four orders carry the customer numbers `1, 1, 3, 5`; the customer table contains numbers 1 to 5. Who has never ordered? (b) On the book's data (the `customers` table of 4.4.10), how many customers have **no** orders? Answer in two ways: with `isin`, then with a `left` join and a count of the missing values. (c) What is the revenue by city?

### Exercise 4.12 ⭐⭐ — An honest chart (section 4.5)

Draw the average amount by channel as bars **sorted in descending order**, with an axis that starts at zero, a title that states the message, and axes named with their unit. Check with code that the bar heights really are the means, that the axis starts at 0 and that the file is saved. Name two defects that a version with a truncated axis and a 3D pie chart would have.

### Exercise 4.13 ⭐⭐ — A unit test (section 4.6)

The delivery rule: pickup at the shop is free; on the Website or Social, \$7, **free from \$100 with tax** (100 included); an unknown channel is an error. (a) List the cases to test, thinking about the **boundaries**. (b) Write the function **with the classic defect** (`>` instead of `>=`) and the tests with `pytest`; observe the failure. (c) Fix it and run again.

### Exercise 4.14 ⭐⭐⭐ — The cost of an algorithm (section 4.8)

We want to count the **pairs of orders placed by the same customer**. (a) How many pairs of orders are there in total among $n=400$? And among $n=800$? What is the factor? (b) Write the "double loop" version and count its iterations. (c) Write an $O(n)$ version with a dictionary of counters (a customer with $c$ orders produces $c(c-1)/2$ pairs). (d) Check that they give the same result. (e) Use the formula to estimate the number of iterations of the double loop for one million orders.

## Solutions

### Solution 4.1

Website: $40+60=100$; Social: $25+35=60$; Shop: $100$. Total: $260$. Shares: $100/260\approx38.5\%$ for the Website, $60/260\approx23.1\%$ for Social, $38.5\%$ for the Shop (the shares must add up to 100%, up to rounding).

```python
orders = [("Website", 40), ("Social", 25), ("Website", 60), ("Shop", 100), ("Social", 35)]
revenue = {}
for channel, amount in orders:
    revenue[channel] = revenue.get(channel, 0) + amount          # .get avoids the KeyError the first time
total = sum(revenue.values())
for channel, value in sorted(revenue.items()):
    print(f"{channel:<10} {f"${value}":>5}   {value / total:6.1%}")
print("total:", total, "| sum of shares:", round(sum(v / total for v in revenue.values()), 6))
```
<!--output-->
```text
Shop        $100    38.5%
Social       $60    23.1%
Website     $100    38.5%
total: 260 | sum of shares: 1.0
```

### Solution 4.2

(a) The program looks up `CATALOG["vase"]`, which does not exist: Python stops with `KeyError: 'vase'` (see 4.1.8 of the book). (b) We catch the error with `try / except KeyError`, and use the offending key that the exception carries. (c) We separate known products from unknown ones **before** calculating. By hand: 2 bowls $=25$ dollars before tax, below the discount threshold; tax $25\times0.19=4.75$; total with tax \$29.75.

```python
CATALOG = {"bowl": 12.5, "cup": 8.0, "tray": 45.0, "candle": 15.9}     # identical to 4.1.10
TAX, DISCOUNT_THRESHOLD, DISCOUNT_RATE = 0.19, 100, 0.10


def subtotal(cart):
    return sum(CATALOG[name] * qty for name, qty in cart)


def discount(before_tax):
    return before_tax * DISCOUNT_RATE if before_tax > DISCOUNT_THRESHOLD else 0.0


cart = [("bowl", 2), ("vase", 1)]
try:
    subtotal(cart)
except KeyError as e:
    print("(a) KeyError, offending key:", e)
    print(f"(b) Sorry, {e.args[0]!r} is not in the catalog. Available: {', '.join(sorted(CATALOG))}.")


```
<!--output-->
```text
(a) KeyError, offending key: 'vase'
(b) Sorry, 'vase' is not in the catalog. Available: bowl, candle, cup, tray.
```

For variant (c), we separate known products from unknown ones **before** calculating:

```python
def careful_total(cart):
    """Returns (total with tax, list of ignored products)."""
    known = [(name, qty) for name, qty in cart if name in CATALOG]
    ignored = [name for name, _ in cart if name not in CATALOG]
    before_tax = subtotal(known)
    net = before_tax - discount(before_tax)
    return round(net * (1 + TAX), 2), ignored


print("(c)", careful_total(cart))
```
<!--output-->
```text
(c) (29.75, ['vase'])
```

We find the \$29.75 worked out by hand, and `'vase'` is reported as ignored. The choice between "reject the cart" (b) and "ignore and report" (c) is a **business decision**, not a technical one: what matters is never to swallow an error in silence.

> ⚠️ **Pitfall.** A bare `except:` (with no error type) catches *everything*, including your own typos: catch only the error you **expect** (`KeyError`, `ValueError`…).

### Solution 4.3

The cart from 4.1.10: subtotal before tax $=117.70$. Loyalty discount: $10\%$, or \$11.77; promo discount: $15\%$, or \$17.655. We keep the better one, the promo: net $=117.70\times0.85=100.045$; with tax $=100.045\times1.19=119.05355\approx119.05$ dollars (against \$126.06 without a code). The cart of 2 cups: before tax $=16$, no loyalty discount (below \$100), 15% promo: net $=13.60$, with tax $=13.60\times1.19=16.184\approx16.18$ dollars.

```python
CODES = {"WELCOME15": 0.15, "SCHOOL5": 0.05}


def total_with_tax(cart, code=None):
    before_tax = subtotal(cart)
    rate = DISCOUNT_RATE if before_tax > DISCOUNT_THRESHOLD else 0.0       # loyalty discount
    if code is not None:
        if code in CODES:
            rate = max(rate, CODES[code])                  # the better of the two, never both
        else:
            print(f"  unknown code {code!r}: ignored")
    return round(before_tax * (1 - rate) * (1 + TAX), 2)


big = [("bowl", 2), ("tray", 1), ("candle", 3)]
print("big cart, no code   :", total_with_tax(big))
print("big cart, WELCOME15 :", total_with_tax(big, "WELCOME15"))
print("big cart, SCHOOL5   :", total_with_tax(big, "SCHOOL5"), "(the 10% loyalty discount is better)")
print("2 cups, WELCOME15   :", total_with_tax([("cup", 2)], "WELCOME15"))
print("2 cups, bogus code  :", total_with_tax([("cup", 2)], "PROMO99"))
assert total_with_tax(big, "WELCOME15") == 119.05 and total_with_tax([("cup", 2)], "WELCOME15") == 16.18
```
<!--output-->
```text
big cart, no code   : 126.06
big cart, WELCOME15 : 119.05
big cart, SCHOOL5   : 126.06 (the 10% loyalty discount is better)
2 cups, WELCOME15   : 16.18
  unknown code 'PROMO99': ignored
2 cups, bogus code  : 19.04
```

The values agree with the hand calculation. Notice the third case: `SCHOOL5` (5%) is **worse** than the loyalty discount (10%), so the total stays the same as without a code.

### Solution 4.4

(a) Ratings $5,4,2,3,5$: three out of five are $\ge4$, that is, $60\%$. (b) In R, a logical test is `TRUE` (1) or `FALSE` (0): the **mean** of a logical test is therefore the **proportion** of `TRUE`. (c) The `dplyr` version. (d) The check with pandas uses exactly the same idea.

```r
ratings <- c(5, 4, 2, 3, 5)
mean(ratings >= 4)                                       # (a): 0.6

df <- read.csv("data/orders.csv")
round(tapply(df$satisfaction >= 4, df$channel, mean), 3) # (b) base R

suppressPackageStartupMessages(library(dplyr))
df |>                                                    # (c) dplyr
  group_by(channel) |>
  summarise(n = n(), satisfied_share = round(mean(satisfaction >= 4), 3))
```
<!--output-->
```text
[1] 0.6
   Shop  Social Website 
  0.956   0.630   0.696 
# A tibble: 3 × 3
  channel     n satisfied_share
  <chr>   <int>           <dbl>
1 Shop      114           0.956
2 Social    138           0.63 
3 Website   148           0.696
```

```python
orders = pd.read_csv("data/orders.csv")
print((orders["satisfaction"] >= 4).groupby(orders["channel"]).mean().round(3))       # (d) pandas
```
<!--output-->
```text
channel
Shop       0.956
Social     0.630
Website    0.696
Name: satisfaction, dtype: float64
```

The three methods give the same proportions: 95.6% of orders satisfied at the **Shop**, 69.6% on the **Website** and 63.0% on **Social**. The Shop is far ahead: pickup is immediate, and satisfaction drops by about 0.18 point per day of delivery time (4.2.5). This is a description of the sample: to know whether a gap is *significant* would require a test, as in 3.4.

### Solution 4.5

(a) `3 4 + 2 *`: push 3 then 4; `+` pops 4 and 3 and pushes 7; push 2; `*` pops 2 and 7 and pushes 14. Result: $(3+4)\times2=14$. For `5 1 2 + 4 * + 3 -`: stack `[5]`, `[5,1]`, `[5,1,2]`; `+` → `[5,3]`; `4` → `[5,3,4]`; `*` → `[5,12]`; `+` → `[17]`; `3` → `[17,3]`; `-` → `[14]`. That is $5+(1+2)\times4-3=14$. **Watch the order**: for `-` and `/`, the **first** value popped is the **right-hand** operand. (c) $80\times(1-0.1)\times1.19=85.68$ dollars.

```python
def evaluate_rpn(expression):
    operations = {"+": lambda a, b: a + b, "-": lambda a, b: a - b,
                  "*": lambda a, b: a * b, "/": lambda a, b: a / b}
    stack = []
    for token in expression.split():
        if token in operations:
            if len(stack) < 2:
                raise ValueError(f"invalid expression: an operand is missing for {token!r}")
            right = stack.pop()                    # the last value pushed is the right-hand operand
            left = stack.pop()
            stack.append(operations[token](left, right))
        else:
            stack.append(float(token))
    if len(stack) != 1:
        raise ValueError("invalid expression: several values are left on the stack")
    return stack[0]


print(evaluate_rpn("3 4 + 2 *"))
print(evaluate_rpn("5 1 2 + 4 * + 3 -"))
print(round(evaluate_rpn("80 1 0.1 - * 1.19 *"), 2))
try:
    evaluate_rpn("3 +")
except ValueError as e:
    print("(d) ValueError:", e)
```
<!--output-->
```text
14.0
14.0
85.68
(d) ValueError: invalid expression: an operand is missing for '+'
```

(d) With `3 +`, the stack holds only one value when `+` arrives: the function must **report the error** rather than crash obscurely on a `pop` from an empty stack.

### Solution 4.6

(a) One packer (free at 0, 4, 8, 12, …): starts 0, 4, 8, 12, 16, 20; waits $0,3,6,9,6,9$; average $33/6=5.5$ min. (b) Two packers, with the orders numbered from 0: order 0 starts at 0 (packer A, free at 4); order 1 starts at 1 (B, free at 5), wait 0; order 2 waits for A until 4: wait 2 (A free at 8); order 3 waits for B until 5: wait 2 (B free at 9); order 4 (arrival 10) finds everyone free: wait 0; order 5 (arrival 11) finds B free since 9: wait 0. Waits $0,0,2,2,0,0$; average $4/6\approx0.67$ min.

```python
import heapq
from collections import deque


def simulate(arrivals, duration, packers):
    free = [0] * packers                       # when each packer will be free (a "heap")
    heapq.heapify(free)
    queue = deque(arrivals)
    waits = []
    while queue:
        arrival = queue.popleft()              # first come, first served
        free_at = heapq.heappop(free)          # the packer who is free earliest
        start = max(arrival, free_at)
        waits.append(start - arrival)
        heapq.heappush(free, start + duration)
    return waits


arrivals = [0, 1, 2, 3, 10, 11]
for k in (1, 2):
    w = simulate(arrivals, 4, k)
    print(f"{k} packer(s): waits {w} | average {sum(w) / len(w):.2f} min")
```
<!--output-->
```text
1 packer(s): waits [0, 3, 6, 9, 6, 9] | average 5.50 min
2 packer(s): waits [0, 0, 2, 2, 0, 0] | average 0.67 min
```

Doubling the staff divides the average wait **by more than eight** (from 5.5 to 0.67 minutes): queues are nonlinear, and that is what the theory mentioned in chapter 2 studies.

### Solution 4.7

(a) In `[1, 2, 2, 2, 5]`, the first position where 2 can be inserted without breaking the order is index 1 (just before the first 2). (b) We look for the **smallest index $p$ such that `items[p] >= x`** (or $n$ if there is none). *Invariant:* all the elements at indices $<lo$ are $<x$ and all those at indices $\ge hi$ are $\ge x$. *Initialization:* $lo=0$, $hi=n$ (empty zones). *Maintenance:* if `items[m] < x`, all the elements at indices $\le m$ are $<x$ (sorted list), so $lo=m+1$; otherwise all those at indices $\ge m$ are $\ge x$, so $hi=m$. *Termination:* the zone $[lo,hi)$ loses at least half its size at each step. On exit $lo=hi$, and the invariant says that $lo$ is the answer. By hand for $x=2$: $[lo,hi)=[0,5)$, $m=2$, `items[2]=2` is not $<2$, so $hi=2$; $m=1$, same thing, $hi=1$; $m=0$, `items[0]=1<2`, so $lo=1$; $lo=hi=1$: the answer is 1. (c) Ratings are whole numbers: the number of 5s is `first_position(items, 6) − first_position(items, 5)`; the code finds 104 ratings of 5 out of 400, as does `Counter`.

```python
import bisect
import random
from collections import Counter


def first_position(items, x):
    lo, hi = 0, len(items)
    while lo < hi:
        m = (lo + hi) // 2
        if items[m] < x:
            lo = m + 1
        else:
            hi = m
    return lo


```

Let us check (a) and (c), then compare the function with `bisect_left` on 1,000 random lists:

```python
print("(a)", first_position([1, 2, 2, 2, 5], 2), "| occurrences of 2:",
      first_position([1, 2, 2, 2, 5], 3) - first_position([1, 2, 2, 2, 5], 2))

ratings = sorted(pd.read_csv("data/orders.csv")["satisfaction"])
fives = first_position(ratings, 6) - first_position(ratings, 5)
print("(c) ratings of 5:", fives, "| Counter:", Counter(ratings)[5])

random.seed(1)
for _ in range(1000):
    items = sorted(random.choices(range(20), k=random.randint(0, 30)))
    x = random.randint(-1, 21)
    assert first_position(items, x) == bisect.bisect_left(items, x)
print("(d) 1000 random lists: same answer as bisect_left")
```
<!--output-->
```text
(a) 1 | occurrences of 2: 3
(c) ratings of 5: 104 | Counter: 104
(d) 1000 random lists: same answer as bisect_left
```

### Solution 4.8

Both sorts are **stable**: the second preserves the order produced by the first for tied elements. So you must sort first by the **secondary** criterion (descending amount), then by the **main** one (channel).

```python
some_orders = [("Website", 40.1), ("Shop", 65.8), ("Website", 19.6), ("Shop", 17.4), ("Social", 30.1), ("Website", 75.0)]
right = sorted(sorted(some_orders, key=lambda o: o[1], reverse=True), key=lambda o: o[0])
print("secondary, then main:")
for o in right:
    print("  ", o)
wrong = sorted(sorted(some_orders, key=lambda o: o[0]), key=lambda o: o[1], reverse=True)
print("the other way round (wrong):")
for o in wrong:
    print("  ", o)
```
<!--output-->
```text
secondary, then main:
   ('Shop', 65.8)
   ('Shop', 17.4)
   ('Social', 30.1)
   ('Website', 75.0)
   ('Website', 40.1)
   ('Website', 19.6)
the other way round (wrong):
   ('Website', 75.0)
   ('Shop', 65.8)
   ('Website', 40.1)
   ('Social', 30.1)
   ('Website', 19.6)
   ('Shop', 17.4)
```

The right result is Shop (65.8 then 17.4), Social (30.1), Website (75.0, 40.1, 19.6). In the swapped version, the last sort is the one on amounts: the channels are mixed up, and their order is preserved only for equal amounts, which does not happen here. An equivalent shortcut: `sorted(some_orders, key=lambda o: (o[0], -o[1]))`.

### Solution 4.9

(a) Day 1: $2\times12.5+0\times8+1\times45+3\times15.9=25+45+47.7=117.7$. Day 2: $12.5+8=20.5$. Day 3: $4\times8+2\times45+15.9=32+90+15.9=137.9$. (b) Discounted prices: $12.5,\;7.2,\;45,\;12.72$. Day 1: $25+45+3\times12.72=108.16$; day 2: $12.5+7.2=19.7$; day 3: $4\times7.2+90+12.72=131.52$. (c) Units per product (sum of the columns): $3,\,5,\,3,\,4$: the cup.

```python
import numpy as np

Q = np.array([[2, 0, 1, 3], [1, 1, 0, 0], [0, 4, 2, 1]])
prices = np.array([12.5, 8, 45, 15.9])
promo = np.array([0, 0.10, 0, 0.20])

print("(a) revenue per day       :", Q @ prices)
print("(b) revenue with promotion:", (Q * (prices * (1 - promo))).sum(axis=1))
print("    shapes:", Q.shape, "*", prices.shape, "->", (Q * prices).shape, "(the vector is repeated on each row)")
products = ["bowl", "cup", "tray", "candle"]
print("(c) units per product:", {p: int(q) for p, q in zip(products, Q.sum(axis=0))}, "-> best:", products[Q.sum(axis=0).argmax()])
```
<!--output-->
```text
(a) revenue per day       : [117.7  20.5 137.9]
(b) revenue with promotion: [108.16  19.7  131.52]
    shapes: (3, 4) * (4,) -> (3, 4) (the vector is repeated on each row)
(c) units per product: {'bowl': 3, 'cup': 5, 'tray': 3, 'candle': 4} -> best: cup
```

`Q * prices` works because the shapes $(3,4)$ and $(4,)$ are **compatible**: NumPy "stretches" the vector over the three rows (broadcasting, 4.4.3). `axis=1` sums **across the columns**, that is, it produces one total per row (per day).

### Solution 4.10

(a) January: Social 50, Website 30, Shop 0 (total 80). February: Website $70+20=90$, Shop 100 (total 190). March: Social 40 (total 40). (b) and (c):

```python
mini = pd.DataFrame({
    "date": pd.to_datetime(["2026-01-05", "2026-01-20", "2026-02-02", "2026-02-10", "2026-02-11", "2026-03-01"]),
    "channel": ["Website", "Social", "Website", "Website", "Shop", "Social"],
    "amount": [30, 50, 70, 20, 100, 40],
})
mini["month"] = mini["date"].dt.month
tab = mini.pivot_table(index="month", columns="channel", values="amount", aggfunc="sum", fill_value=0)
tab["total"] = tab.sum(axis=1)
print(tab)

```
<!--output-->
```text
channel  Shop  Social  Website  total
month                                
1           0      50       30     80
2         100       0       90    190
3           0      40        0     40
```

On the 400 orders (the `df` table from the setup, with its `date` and `customer_id` columns):

```python
# --- the 400 orders (the `df` table from the setup)
df["month"] = df["date"].dt.month

by_month = df.pivot_table(index="month", columns="channel", values="amount", aggfunc="sum", fill_value=0).round(0)
by_month["total"] = by_month.sum(axis=1)
print()
print(by_month)
print("month with the highest revenue:", by_month["total"].idxmax(), f"(${by_month['total'].max():,.0f})")

names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
by_day = df["date"].dt.dayofweek.value_counts().sort_index()
print()
print({names[j]: int(n) for j, n in by_day.items()})
print("busiest day:", names[by_day.idxmax()])
```
<!--output-->
```text

channel    Shop  Social  Website   total
month                                   
1        1861.0   853.0   1483.0  4197.0
2        1316.0  1366.0   1863.0  4545.0
3        1948.0  2073.0   2037.0  6058.0
4        1648.0   998.0   1752.0  4398.0
5        1755.0  1473.0   1672.0  4900.0
month with the highest revenue: 3 ($6,058)

{'Monday': 53, 'Tuesday': 63, 'Wednesday': 65, 'Thursday': 53, 'Friday': 51, 'Saturday': 52, 'Sunday': 63}
busiest day: Wednesday
```

The table drawn up by hand is reproduced exactly by `pivot_table` (`fill_value=0` replaces the empty cells with 0 instead of `NaN`). On the 400 orders, **March** is the month with the highest revenue (\$6,058). Be careful, though, when comparing months that are **unequally covered**: our data run from January 5 to May 24, so January (27 days) and May (24 days) are incomplete, whereas March is complete: an incomplete month is a classic trap when reading results. As for the day of the week, the 140 days of the period contain exactly 20 Mondays, 20 Tuesdays, and so on; since the dates were drawn **at random and uniformly**, the gaps (from 51 orders on Friday to 65 on Wednesday) are nothing but sampling chance. With real sales, such differences would guide opening hours; here, you must be careful not to "interpret" them.

### Solution 4.11

(a) Numbers 2 and 4 do not appear in any order: these are the **dormant** customers. (b) and (c):

```python
few_customers = pd.DataFrame({"customer_id": [1, 2, 3, 4, 5]})
few_orders = pd.DataFrame({"customer_id": [1, 1, 3, 5]})
print("(a) no orders:", few_customers[~few_customers["customer_id"].isin(few_orders["customer_id"])]["customer_id"].tolist())

rng_c = np.random.default_rng(11)                                   # same recipe as in 4.4.10
customers = pd.DataFrame({
    "customer_id": np.arange(1, 126),
    "city": rng_c.choice(["City H", "City F", "City G", "City E", "City B"], size=125, p=[0.4, 0.2, 0.2, 0.1, 0.1]),
})

# method 1: isin
dormant1 = customers[~customers["customer_id"].isin(df["customer_id"])]
# method 2: "left" join from the customers to the number of orders per customer
order_counts = df.groupby("customer_id").size().rename("order_count").reset_index()
joined = customers.merge(order_counts, on="customer_id", how="left")
dormant2 = joined[joined["order_count"].isna()]
print("(b) dormant customers:", len(dormant1), "=", len(dormant2), "| identical:",
      dormant1["customer_id"].tolist() == dormant2["customer_id"].tolist())
print("    including customers 121 to 125:", sorted(set(range(121, 126)) & set(dormant1["customer_id"])))

city_revenue = df.merge(customers, on="customer_id", how="left").groupby("city")["amount"].sum().round(0).sort_values(ascending=False)
print("(c) revenue by city:")
print(city_revenue)
print("sum:", city_revenue.sum(), "| total of the orders:", round(df["amount"].sum()))
```
<!--output-->
```text
(a) no orders: [2, 4]
(b) dormant customers: 11 = 11 | identical: True
    including customers 121 to 125: [121, 122, 123, 124, 125]
(c) revenue by city:
city
City H    10491.0
City G     5492.0
City F     4518.0
City E     2352.0
City B     1245.0
Name: amount, dtype: float64
sum: 24098.0 | total of the orders: 24098
```

The final consistency check (the **sum by city equals the total**) is a reflex: a join that duplicated or lost rows (duplicate keys, or keys missing with `inner`) would silently distort the totals. That is why we specify `how="left"` when we want to keep all the orders. Eleven customers out of 125 have never ordered: the five customers 121 to 125 (dormant **by construction**, as the result confirms) and six others that chance left out. City H alone brings in nearly 44% of the revenue.

### Solution 4.12

The message is visible at a glance if the bars are sorted and the axis starts at zero (the length of the bar carries the information, see 4.5.6).

```python
import os
import tempfile
import matplotlib.pyplot as plt

means = df.groupby("channel")["amount"].mean().sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(6, 3.4))
bars = ax.bar(means.index, means.values, color="#2a78d6")
ax.bar_label(bars, fmt="%.1f")                                   # value written above each bar
ax.set_ylim(bottom=0)
ax.set_title("The shop has the highest average order value")
ax.set_xlabel("sales channel")
ax.set_ylabel("average amount per order ($)")

path = os.path.join(tempfile.mkdtemp(), "average-order.png")
fig.savefig(path, dpi=150, bbox_inches="tight")

print("order of the bars:", [t.get_text() for t in ax.get_xticklabels()])
print("heights = means:", np.allclose([b.get_height() for b in bars], means.values))
print("vertical axis starts at:", ax.get_ylim()[0])
print("file saved:", os.path.getsize(path) > 0)
plt.close(fig)
```
<!--output-->
```text
order of the bars: ['Shop', 'Website', 'Social']
heights = means: True
vertical axis starts at: 0.0
file saved: True
```

The means by channel are the ones obtained in 4.1.9 (the Shop ahead of the Website, then Social). **Defects of a rigged version:** (1) a truncated axis (for example from \$45 to \$75) would make the Shop's bar look several times taller than Social's, although the real gap is around 50%; (2) a 3D pie chart distorts areas through perspective and forces the eye to compare angles, which it does very badly; for three categories, sorted bars are always easier to read.

### Solution 4.13

(a) Cases to test: shop at any amount (0); Website at 99.99 (7); Website **at exactly 100.00** (0, the boundary); Website at 150 (0); Social at 50 (7); unknown channel (error). The **boundaries** are where bugs hide. (b) The faulty version uses `>`: a cart at exactly \$100.00 would pay \$7.

```bash
cat > shipping_fees.py <<'EOF'
def shipping_fee(channel, total_with_tax):
    """Shipping fee in $: 0 at the shop; otherwise $7, free from $100 with tax."""
    if channel == "Shop":
        return 0.0
    if channel in ("Website", "Social"):
        return 0.0 if total_with_tax > 100 else 7.0      # <-- deliberate defect: should be >=
    raise ValueError(f"unknown channel: {channel!r}")
EOF

```

Next we write the tests, with `pytest.mark.parametrize` to replay the same test on several cases, then we run them:

```bash
cat > test_shipping_fees.py <<'EOF'
import pytest
from shipping_fees import shipping_fee

@pytest.mark.parametrize("channel, total, expected", [
    ("Shop", 20.0, 0.0),
    ("Website", 99.99, 7.0),
    ("Website", 100.0, 0.0),        # the boundary: 100 included
    ("Website", 150.0, 0.0),
    ("Social", 50.0, 7.0),
])
def test_fee(channel, total, expected):
    assert shipping_fee(channel, total) == expected

def test_unknown_channel():
    with pytest.raises(ValueError):
        shipping_fee("Phone", 10.0)
EOF

python -m pytest -q --color=no --tb=short -p no:cacheprovider test_shipping_fees.py 2>&1 | sed -E 's/ in [0-9.]+s//'
```
<!--output-->
```text
..F...                                                                   [100%]
=================================== FAILURES ===================================
_________________________ test_fee[Website-100.0-0.0] __________________________
test_shipping_fees.py:12: in test_fee
    assert shipping_fee(channel, total) == expected
E   AssertionError: assert 7.0 == 0.0
E    +  where 7.0 = shipping_fee('Website', 100.0)
=========================== short test summary info ============================
FAILED test_shipping_fees.py::test_fee[Website-100.0-0.0] - AssertionError: a...
1 failed, 5 passed
```

The boundary test found the defect: for \$100.00, the function returns 7 instead of 0; the other five tests pass, proof that a "middle" test would have seen nothing. (c) We fix it (`>=`) and run again:

```bash
sed -i 's/total_with_tax > 100 else/total_with_tax >= 100 else/; s/ *# <-- deliberate defect.*//' shipping_fees.py
python -m pytest -q --color=no --tb=short -p no:cacheprovider test_shipping_fees.py 2>&1 | sed -E 's/ in [0-9.]+s//'
```
<!--output-->
```text
......                                                                   [100%]
6 passed
```

> 🛠️ **Key takeaway.** Test the **boundaries** (just below, exactly at, just above) and the **error cases**. Written once, these tests will protect the \$100 rule from any future regression.

### Solution 4.14

(a) The number of pairs among $n$ elements is $\binom n2=n(n-1)/2$: for $n=400$, $400\times399/2=79{,}800$; for $n=800$, $800\times799/2=319{,}600$. The factor is $319{,}600/79{,}800\approx4.005$: **doubling $n$ quadruples** the work, the signature of an $O(n^2)$ cost. (b)–(d):

```python
from math import comb
import time

ids = df["customer_id"].tolist()                         # the 400 customer numbers (4.4.5)


def pairs_double_loop(ids):
    iterations, pairs = 0, 0
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            iterations += 1
            if ids[i] == ids[j]:
                pairs += 1
    return pairs, iterations


def pairs_dictionary(ids):
    counters = {}
    for c in ids:                                       # a single pass: O(n)
        counters[c] = counters.get(c, 0) + 1
    return sum(k * (k - 1) // 2 for k in counters.values()), len(ids)


```

We compare the two versions on the first 200 orders, then on all 400, and we time them:

```python
for n in (200, 400):
    p1, iterations = pairs_double_loop(ids[:n])
    p2, steps = pairs_dictionary(ids[:n])
    print(f"n = {n}: double loop {iterations:>6} iterations | dictionary {steps:>3} steps | "
          f"same-customer pairs: {p1} = {p2}")

t0 = time.perf_counter(); pairs_double_loop(ids); t1 = time.perf_counter()
pairs_dictionary(ids); t2 = time.perf_counter()
print("the dictionary version is faster:", (t2 - t1) < (t1 - t0))
print("ratio of iterations when n doubles (200 -> 400):", round(79800 / 19900, 2), "for the double loop, 2.0 for the dictionary")
print("(e) for n = 1,000,000:", f"{comb(1_000_000, 2):,}", "iterations of the double loop")
```
<!--output-->
```text
n = 200: double loop  19900 iterations | dictionary 200 steps | same-customer pairs: 212 = 212
n = 400: double loop  79800 iterations | dictionary 400 steps | same-customer pairs: 702 = 702
the dictionary version is faster: True
ratio of iterations when n doubles (200 -> 400): 4.01 for the double loop, 2.0 for the dictionary
(e) for n = 1,000,000: 499,999,500,000 iterations of the double loop
```

Both versions count **the same number of pairs** (702 among the 400 orders, 212 among the first 200), but one makes 79,800 iterations and the other 400 steps. When $n$ goes from 200 to 400, the double loop takes $\approx4$ times longer (19,900 → 79,800), the dictionary only 2 times. For a million orders the double loop would make about $5\times10^{11}$ iterations, that is, hours or even days of computation against a fraction of a second for the dictionary: **same result, two worlds of cost**. Only the time measurement depends on the machine; the boolean "the dictionary is faster" is `True` everywhere, and the iteration counts are exact.


---

# Chapter 5: Databases and SQL — exercises and applications

> 🧭 This workbook chapter goes with chapter 5 of the book. The **applications** are small guided studies (rebuild the database, spot the best customers, segment the customer base…); the **exercises** are for you to work on alone before reading the **solutions**. Everything relies on the book's shop database (`data/shop.db`: 80 customers, 16 products, 400 orders, 693 order lines). **"Today's" date is December 31, 2025.** Prerequisites: sections 5.1 to 5.4 of the book.

## Setup

The workbook is self-contained: we open an **in-memory copy** of the supplied database, so that we can create and delete trial tables without ever changing the original file. The `sql` blocks run on this connection `con`.

```python
import sqlite3
import pandas as pd

con = sqlite3.connect(":memory:")
sqlite3.connect("data/shop.db").backup(con)            # copy of the supplied database
con.execute("PRAGMA foreign_keys = ON")                # SQLite enforces foreign keys only on request
print([r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")])
```
<!--output-->
```text
['categories', 'customers', 'order_lines', 'orders', 'products']
```

## Applications

### Application 5.1 — Rebuild the shop's database

**Goal.** Understand how the book's database was made: write its skeleton, then regenerate it with the supplied script and check that it is identical to the file.

**Step 1: the skeleton.** The first three tables (the **category**, the **product** and the **customer**) depend only on themselves or on tables already created. Let us create them in an empty database.

```python
skeleton = sqlite3.connect(":memory:")
skeleton.execute("PRAGMA foreign_keys = ON")
skeleton.executescript("""
CREATE TABLE categories (category_id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY, name TEXT NOT NULL,
    category_id INTEGER NOT NULL REFERENCES categories(category_id),
    list_price REAL NOT NULL CHECK (list_price > 0));
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY, first_name TEXT NOT NULL, last_name TEXT NOT NULL, city TEXT NOT NULL,
    signup_date TEXT NOT NULL, phone TEXT,
    referrer_id INTEGER REFERENCES customers(customer_id));
""")
```

**Step 2: the tables that reference the previous ones.** An order references a customer; an order line references an order and a product, and its primary key is the pair (order, product).

```python
skeleton.executescript("""
CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
    order_date TEXT NOT NULL,
    channel TEXT NOT NULL CHECK (channel IN ('Social', 'Website', 'Shop')),
    amount REAL NOT NULL, delivery_days INTEGER NOT NULL,
    satisfaction INTEGER CHECK (satisfaction BETWEEN 1 AND 5));
CREATE TABLE order_lines (
    order_id INTEGER NOT NULL REFERENCES orders(order_id),
    product_id INTEGER NOT NULL REFERENCES products(product_id),
    quantity INTEGER NOT NULL CHECK (quantity > 0), unit_price REAL NOT NULL,
    PRIMARY KEY (order_id, product_id));
""")
print([r[0] for r in skeleton.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")])
```
<!--output-->
```text
['categories', 'customers', 'order_lines', 'orders', 'products']
```

**Step 3: filling the tables.** The rows of this database are not typed by hand: they are **simulated** by the function `build_shop()` of the script `build/shop_db.py`, with a fixed seed. It reads the 400 orders of the file `data/orders.csv`, gives each a date and a customer, invents the list of customers (including a few who never order) and makes up each order from one to three products, so that the sum (quantity × price) comes to the amount. Let us regenerate the database and compare it with the supplied file, table by table.

```python
import sys
sys.path.insert(0, "build")
from shop_db import build_shop

fresh = build_shop()
for table in ["categories", "products", "customers", "orders", "order_lines"]:
    a = fresh.execute(f"SELECT * FROM {table} ORDER BY 1, 2").fetchall()
    b = con.execute(f"SELECT * FROM {table} ORDER BY 1, 2").fetchall()
    print(f"{table:12s} {len(a):4d} rows; identical to the supplied file: {a == b}")
```
<!--output-->
```text
categories      4 rows; identical to the supplied file: True
products       16 rows; identical to the supplied file: True
customers      80 rows; identical to the supplied file: True
orders        400 rows; identical to the supplied file: True
order_lines   693 rows; identical to the supplied file: True
```

**Step 4: check consistency.** A manufactured database must be **checked**. Three checks: each order comes to its amount; each referenced customer exists; all the dates are in the year 2025.

```sql
SELECT
  (SELECT COUNT(*) FROM orders AS o
    WHERE ABS(o.amount - (SELECT SUM(quantity * unit_price) FROM order_lines AS l
                          WHERE l.order_id = o.order_id)) > 0.005)                       AS inconsistent_orders,
  (SELECT COUNT(*) FROM orders WHERE customer_id NOT IN (SELECT customer_id FROM customers)) AS unknown_customers,
  (SELECT COUNT(*) FROM orders WHERE order_date NOT BETWEEN '2025-01-01' AND '2025-12-31') AS dates_outside_2025;
```
<!--output-->
```text
 inconsistent_orders  unknown_customers  dates_outside_2025
                   0                  0                   0
```

> **Going further.** Change the seed in `build/shop_db.py` (on a working copy!) and run it again: which of the shop's statistics stay stable (the number of orders? the average order value?) and which ones move (the names? the dormant customers?)?

### Application 5.2 — Import a CSV and give it a real schema

**Goal.** Start from a raw CSV file, of the kind you receive in practice, and turn it into a **designed** table, with a primary key and constraints.

**Step 1: the quick import.** `pandas` loads the CSV into SQLite in one go; the types are guessed, but no rule is set.

```python
raw = sqlite3.connect(":memory:")
pd.read_csv("data/orders.csv").to_sql("orders_csv", raw, index=False)
print(raw.execute("SELECT sql FROM sqlite_master").fetchone()[0])
```
<!--output-->
```text
CREATE TABLE "orders_csv" (
"channel" TEXT,
  "amount" REAL,
  "delivery_days" INTEGER,
  "satisfaction" INTEGER
)
```

**Step 2: the designed table.** We create a real table with a number, types and business rules, then copy the CSV data into it with `INSERT ... SELECT`.

```python
raw.executescript("""
CREATE TABLE clean_orders (
    order_id INTEGER PRIMARY KEY,
    channel TEXT NOT NULL CHECK (channel IN ('Social', 'Website', 'Shop')),
    amount REAL NOT NULL CHECK (amount > 0),
    delivery_days INTEGER NOT NULL CHECK (delivery_days >= 0),
    satisfaction INTEGER CHECK (satisfaction BETWEEN 1 AND 5));
INSERT INTO clean_orders (channel, amount, delivery_days, satisfaction)
SELECT channel, amount, delivery_days, satisfaction FROM orders_csv;
""")
print(raw.execute("SELECT COUNT(*), ROUND(AVG(amount), 2) FROM clean_orders").fetchone())
```
<!--output-->
```text
(400, 60.25)
```

**Step 3: the table defends itself.** Let us try to slip in some absurd rows: a negative amount, a score of 9, an unknown channel.

```python
for row in ["('Website', -5, 2, 4)", "('Website', 50, 2, 9)", "('Market', 50, 2, 4)"]:
    try:
        raw.execute(f"INSERT INTO clean_orders (channel, amount, delivery_days, satisfaction) VALUES {row}")
        print(row, "-> accepted (!)")
    except sqlite3.IntegrityError as error:
        print(row, "-> rejected:", error)
```
<!--output-->
```text
('Website', -5, 2, 4) -> rejected: CHECK constraint failed: amount > 0
('Website', 50, 2, 9) -> rejected: CHECK constraint failed: satisfaction BETWEEN 1 AND 5
('Market', 50, 2, 4) -> rejected: CHECK constraint failed: channel IN ('Social', 'Website', 'Shop')
```

**Questions.** (1) Which constraint rejected each of the three rows? (2) What other checks would you add (an upper limit for the amount? a date?)? (3) Why could the CSV table not reject these rows?

### Application 5.3 — The ten best customers

**Context.** The owner wants to know her ten best customers. We join customers and orders, group by customer, and sort by decreasing revenue.

```sql
SELECT c.customer_id,
       c.first_name || ' ' || c.last_name   AS customer,
       c.city,
       COUNT(*)                     AS orders,
       ROUND(SUM(o.amount), 2)      AS revenue,
       ROUND(AVG(o.amount), 2)      AS average_order,
       MAX(o.order_date)            AS last_order
FROM customers AS c
JOIN orders AS o ON o.customer_id = c.customer_id
GROUP BY c.customer_id
ORDER BY revenue DESC
LIMIT 10;
```
<!--output-->
```text
 customer_id     customer   city  orders  revenue  average_order last_order
           2   Sam Foster City A      23   1874.3          81.49 2025-12-24
           1   Wes Harris City C      28   1701.7          60.77 2025-12-20
          47  Ines Miller City C      22   1317.3          59.88 2025-12-17
          11  Luke Garcia City H      18   1218.9          67.72 2025-12-29
          45 Anna Bennett City A      15   1009.3          67.29 2025-12-25
          17  Leah Foster City A      15    937.6          62.51 2025-12-22
          39    Lou Smith City F      10    833.1          83.31 2025-12-10
          27   Zoe Garcia City G      13    808.9          62.22 2025-12-28
          14 Jules Garcia City G       5    566.0         113.20 2025-11-09
          51   Elsa Green City D      12    552.0          46.00 2025-12-10
```

**Reading the result.** The best customer by revenue is Sam Foster (\$1,874, average order value of \$81); the most loyal is Wes Harris (28 orders). The tenth (Elsa Green) brings in \$552, **less than a third** of the first: the customer base is very unequal. Notice `GROUP BY c.customer_id` and not `GROUP BY c.last_name`: grouping by name would have merged the namesakes.

**Your turn.** (1) Add each customer's share of total revenue (use a subquery, 5.2.6). (2) Add the channel each customer uses most (hint: a window function or a correlated subquery).

### Application 5.4 — Revenue by month and by channel

**Context.** We want a table with one channel per column: a **cross tabulation** (*pivot*). The trick `SUM(CASE WHEN … THEN … ELSE 0 END)` puts each channel in its own column.

```sql
SELECT strftime('%Y-%m', order_date) AS month,
       ROUND(SUM(CASE WHEN channel = 'Social'  THEN amount ELSE 0 END)) AS social,
       ROUND(SUM(CASE WHEN channel = 'Website' THEN amount ELSE 0 END)) AS website,
       ROUND(SUM(CASE WHEN channel = 'Shop'    THEN amount ELSE 0 END)) AS shop,
       ROUND(SUM(amount))                                               AS total
FROM orders
GROUP BY month
ORDER BY month;
```
<!--output-->
```text
  month  social  website   shop  total
2025-01   262.0    379.0  356.0  996.0
2025-02   382.0    203.0  582.0 1168.0
2025-03   737.0    824.0  126.0 1687.0
2025-04   367.0    919.0  557.0 1843.0
2025-05   693.0    679.0  942.0 2314.0
2025-06   816.0    723.0  951.0 2491.0
2025-07   647.0    992.0  932.0 2571.0
2025-08   601.0   1161.0  672.0 2435.0
2025-09   454.0    675.0  584.0 1713.0
2025-10   324.0    531.0  416.0 1272.0
2025-11   551.0    759.0  974.0 2284.0
2025-12   928.0    960.0 1437.0 3325.0
```

**Reading the result.** The website leads in seven months out of twelve, the shop in five (February, May, June, November and December, when it makes \$1,437 out of \$3,325), the Social channel never; its best month is December (\$928). The three columns add up to the `total` column (to within a dollar, because of rounding): it is a common-sense check.

**Your turn.** Add a column "Social channel's share" as a percentage of the month's total, then find the month in which it is highest.

### Application 5.5 — Spot the "dormant" customers

**Context.** A customer who used to buy regularly and no longer comes back is a warning sign (it is called *churn* when they leave for good). A **dormant** customer has placed **at least 3 orders** but **none for more than 90 days** before the cutoff date (December 31, 2025). The threshold can be computed: `date('2025-12-31', '-90 days')` gives October 2, 2025.

```sql
SELECT c.customer_id,
       c.first_name || ' ' || c.last_name   AS customer,
       COUNT(*)                     AS orders,
       MAX(o.order_date)            AS last_order,
       CAST(julianday('2025-12-31') - julianday(MAX(o.order_date)) AS INTEGER) AS days_without_purchase
FROM customers AS c
JOIN orders AS o ON o.customer_id = c.customer_id
GROUP BY c.customer_id
HAVING COUNT(*) >= 3 AND MAX(o.order_date) < '2025-10-02'
ORDER BY days_without_purchase DESC;
```
<!--output-->
```text
 customer_id    customer  orders last_order  days_without_purchase
          20 Adam Garcia       3 2025-05-07                    238
          62  Anna Evans       3 2025-06-16                    198
          37 Elsa Harris       3 2025-07-21                    163
          16  Alex Kelly       5 2025-07-26                    158
          40  Ines Evans       3 2025-08-14                    139
          50  Lina Evans       4 2025-08-17                    136
           8 Theo Miller       6 2025-08-30                    123
           6  Hugo Kelly       6 2025-09-24                     98
          29  Noah Kelly       7 2025-09-26                     96
```

**Reading the result.** Nine customers meet these criteria: that is the owner's win-back list. The one away the longest (Adam Garcia, last order on May 7) has not come back for 238 days. Note the use of `HAVING` with **two conditions on the group**: the number of orders **and** the date of the last one.

**Your turn.** Add each dormant customer's past revenue and sort the win-back list by decreasing value: whom should the owner write to first?

### Application 5.6 — Segment the customer base by spending quartiles

**Context.** Marketers like **RFM** segmentations: **R**ecency (how long since the customer last bought?), **F**requency (how many times have they bought?), **M**onetary value (how much have they spent?). Two steps: a first CTE computes the three indicators per customer; the second uses `NTILE(4)`, which splits the customers, sorted by decreasing spending, into **4 groups of equal size**, give or take one (quartiles).

```sql
WITH rfm AS (
    SELECT customer_id,
           CAST(julianday('2025-12-31') - julianday(MAX(order_date)) AS INTEGER) AS recency_days,
           COUNT(*)                     AS frequency,
           ROUND(SUM(amount), 2)        AS spending
    FROM orders
    GROUP BY customer_id
),
segments AS (
    SELECT *, NTILE(4) OVER (ORDER BY spending DESC) AS quartile
    FROM rfm
)
SELECT quartile,
       COUNT(*)                          AS customers,
       ROUND(MIN(spending))              AS min_spending,
       ROUND(MAX(spending))              AS max_spending,
       ROUND(SUM(spending))              AS total_spending,
       ROUND(AVG(frequency), 1)          AS mean_purchases,
       ROUND(AVG(recency_days))          AS days_since_last_purchase
FROM segments
GROUP BY quartile
ORDER BY quartile;
```
<!--output-->
```text
 quartile  customers  min_spending  max_spending  total_spending  mean_purchases  days_since_last_purchase
        1         17         427.0        1874.0         14063.0            12.6                      20.0
        2         17         270.0         427.0          5678.0             5.8                      49.0
        3         16         122.0         270.0          3086.0             3.6                      66.0
        4         16          33.0         122.0          1270.0             1.8                     153.0
```

**Reading the result.** Quartile 1 (the 17 biggest customers) spends **\$14,063 out of \$24,098**, or **58%** of revenue, and these customers last came back 20 days ago on average. Quartile 4 (16 customers) accounts for only 5% and has not come back for 153 days on average. We recognize the **Pareto** principle ("80-20", here closer to "25-58"): a minority of customers makes up a majority of revenue. This information changes the strategy: pamper quartile 1, win back quartile 3, do not chase quartile 4 too hard.

**Your turn.** Replace `NTILE(4)` with `NTILE(10)`: what share of revenue does the top decile make?

### Application 5.7 — Time in the data: a complete calendar, and the time between orders

**Context.** A sales table contains only the days on which there were sales: the days **without** sales do not appear, which distorts daily averages. The classic remedy: generate **every day** of the year with a recursive CTE, then join them to the orders with a `LEFT JOIN`.

```sql
WITH RECURSIVE days(d) AS (
    SELECT '2025-01-01'
    UNION ALL
    SELECT date(d, '+1 day') FROM days WHERE d < '2025-12-31'
),
sales_per_day AS (
    SELECT j.d, COUNT(o.order_id) AS orders
    FROM days AS j
    LEFT JOIN orders AS o ON o.order_date = j.d
    GROUP BY j.d
)
SELECT strftime('%Y-%m', d)          AS month,
       COUNT(*)                      AS days,
       SUM(orders = 0)               AS days_without_orders,
       ROUND(AVG(orders), 2)         AS orders_per_day
FROM sales_per_day
GROUP BY month
ORDER BY month;
```
<!--output-->
```text
  month  days  days_without_orders  orders_per_day
2025-01    31                   19            0.52
2025-02    28                   15            0.71
2025-03    31                   15            0.81
2025-04    30                    7            1.20
2025-05    31                    9            1.16
2025-06    30                   10            1.10
2025-07    31                    7            1.35
2025-08    31                    7            1.42
2025-09    30                    8            1.03
2025-10    31                   18            0.65
2025-11    30                    7            1.33
2025-12    31                   10            1.84
```

**Reading the result.** In January, **19 days out of 31** went by without a single order, and they appear in no sales table. Without the calendar, December's "average per day" would be computed only over the days when something was sold (and so **overestimated**); with it, the average covers all 31 days. This is a concrete example of **selection bias** in a query: the days without sales are missing from the table, and therefore invisible.

**Part two: the time between two orders by the same customer.** For each order, `LAG(order_date)` computed *within the customer's partition* gives the date of their previous order. Here is what this gives for customer no. 1.

```sql
SELECT customer_id, order_date,
       LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS previous_order,
       CAST(julianday(order_date)
            - julianday(LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date, order_id))
            AS INTEGER)                                                              AS days_elapsed
FROM orders
WHERE customer_id = 1
ORDER BY order_date, order_id
LIMIT 6;
```
<!--output-->
```text
 customer_id order_date previous_order  days_elapsed
           1 2025-01-05            NaN           NaN
           1 2025-02-01     2025-01-05          27.0
           1 2025-02-11     2025-02-01          10.0
           1 2025-02-14     2025-02-11           3.0
           1 2025-03-08     2025-02-14          22.0
           1 2025-03-09     2025-03-08           1.0
```

**Your turn.** How many days without orders are there in total over the year? Which month has the longest run of consecutive days without orders (hint: number the days, 5.3.2)?

### Application 5.8 — The referral network: chains and revenue generated

**Context.** The book counted each ambassador's referrals. We now want to see **the complete referral chain** of each member of a network, and put a figure on what the network brings in. The text `path` glues the names together along the branch (it also lets us sort in tree-traversal order).

```sql
WITH RECURSIVE tree(customer_id, depth, path) AS (
    SELECT customer_id, 0, first_name || ' ' || last_name
    FROM customers
    WHERE customer_id = 10
    UNION ALL
    SELECT c.customer_id, t.depth + 1, t.path || ' > ' || c.first_name || ' ' || c.last_name
    FROM customers AS c
    JOIN tree      AS t ON c.referrer_id = t.customer_id
)
SELECT customer_id, depth, path
FROM tree
ORDER BY path;
```
<!--output-->
```text
 customer_id  depth                                                              path
          10      0                                                        Lou Miller
          14      1                                         Lou Miller > Jules Garcia
          23      2                            Lou Miller > Jules Garcia > Hugo Green
          28      3              Lou Miller > Jules Garcia > Hugo Green > Anna Martin
          55      4 Lou Miller > Jules Garcia > Hugo Green > Anna Martin > Theo Green
          18      1                                           Lou Miller > Sam Miller
```

**Reading the result.** Each customer's `path` gives **their entire referral chain** from the ambassador: Theo Green (depth 4) came through Anna Martin, who came through Hugo Green, who came through Jules Garcia, who came through Lou Miller. Notice that Lou Miller (customer no. 10) **has never placed an order**: this is one of the fourteen customers who registered without buying. Yet this ambassador brought in five customers: a query that looked only at purchases would judge them worthless.

**Your turn.** Compute the revenue **generated** by this network (the sum of its members' orders, without the root): it is the basis for a referral bonus. (The solution to exercise 5.10 does this calculation for the three largest networks.)

### Application 5.9 — Measure the gain from an index

**Context.** On 400 rows, an index changes nothing. To **see it**, we build a table of 500,000 rows with a recursive CTE, then time the same search before and after creating an index.

```python
import time

con.executescript("""
CREATE TABLE ex_big (id INTEGER PRIMARY KEY, customer_id INTEGER, amount REAL);
WITH RECURSIVE s(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM s WHERE i < 500000)
INSERT INTO ex_big SELECT i, (i * 7919) % 50000, ROUND(10 + (i * 31) % 190, 2) FROM s;
""")

def duration(repetitions=20):
    start = time.perf_counter()
    for k in range(repetitions):
        con.execute("SELECT COUNT(*), SUM(amount) FROM ex_big WHERE customer_id = ?", (123 + k,)).fetchone()
    return (time.perf_counter() - start) / repetitions

without_index = duration()
con.execute("CREATE INDEX idx_big_customer ON ex_big(customer_id)")
with_index = duration()
print("rows in the table:", con.execute("SELECT COUNT(*) FROM ex_big").fetchone()[0])
print("the index speeds up the search:", without_index > 10 * with_index)
con.execute("DROP TABLE ex_big")
```
<!--output-->
```text
rows in the table: 500000
the index speeds up the search: True
```

**Reading the result.** The exact durations depend on your machine; the program therefore prints only a robust **verdict** (the gain exceeds a factor of ten). Print `without_index / with_index` to find the exact factor on your machine. Check too, with `EXPLAIN QUERY PLAN`, that the query goes from `SCAN` to `SEARCH`.

**Your turn.** Measure the opposite effect: how long does it take to insert 100,000 rows with and without an index? (An index is not free: see 5.4.5.)

### Application 5.10 — From the relational database to JSON documents

**Context.** A document database stores an order in **a single document**. We rebuild these documents from our five tables, query them in Python, and compare with the SQL answer.

```python
import json

lines = {}
for i, product, category, quantity, price in con.execute("""
        SELECT l.order_id, p.name, cat.name, l.quantity, l.unit_price
        FROM order_lines AS l
        JOIN products AS p ON p.product_id = l.product_id
        JOIN categories AS cat ON cat.category_id = p.category_id
        ORDER BY l.order_id, l.product_id"""):
    lines.setdefault(i, []).append({"product": product, "category": category, "quantity": quantity, "price": price})

documents = [
    {"_id": i, "date": date, "channel": channel, "amount": amount,
     "customer": {"id": customer_id, "name": f"{first_name} {last_name}", "city": city}, "lines": lines[i]}
    for i, date, channel, amount, customer_id, first_name, last_name, city in con.execute("""
        SELECT o.order_id, o.order_date, o.channel, o.amount, c.customer_id, c.first_name, c.last_name, c.city
        FROM orders AS o JOIN customers AS c ON c.customer_id = o.customer_id ORDER BY o.order_id""")
]
print(len(documents), "documents")
print(json.dumps(documents[2], ensure_ascii=False))
```
<!--output-->
```text
400 documents
{"_id": 3, "date": "2025-01-04", "channel": "Social", "amount": 88.2, "customer": {"id": 3, "name": "Adam Miller", "city": "City F"}, "lines": [{"product": "Ceramic bowl", "category": "Pottery", "quantity": 1, "price": 17.84}, {"product": "Hand-painted vase", "category": "Pottery", "quantity": 1, "price": 64.42}, {"product": "Olive oil soap", "category": "Cosmetics", "quantity": 1, "price": 5.94}]}
```

**Querying the documents.** The orders of at least \$100 that contain a piece of jewelry, in Python on the documents, then in SQL on the tables: the two answers must agree.

```python
with_jewelry = [d["_id"] for d in documents
                if d["amount"] >= 100 and any(l["category"] == "Jewelry" for l in d["lines"])]
sql = """SELECT COUNT(DISTINCT o.order_id) FROM orders AS o
         JOIN order_lines AS l ON l.order_id = o.order_id
         JOIN products AS p ON p.product_id = l.product_id
         WHERE o.amount >= 100 AND p.category_id = 3"""
print("document version (Python)  :", len(with_jewelry))
print("relational version (SQL)   :", con.execute(sql).fetchone()[0])
print("documents to change if customer no. 2 moves:", sum(1 for d in documents if d["customer"]["id"] == 2))
```
<!--output-->
```text
document version (Python)  : 27
relational version (SQL)   : 27
documents to change if customer no. 2 moves: 23
```

**Reading the result.** Same result, two philosophies: one **rebuilds** the links when reading (join), the other **pre-assembled** them when writing (nesting). But nesting has a price: the customer's city is copied into each of their 23 documents, and all of them would have to be changed: this is the update anomaly of 5.4.1.

**Your turn.** Store these documents in a SQLite table (`CREATE TABLE ex_docs (doc TEXT)`) and compute the average order value per channel with `json_extract`.

### Application 5.11 — A cache in Python

**Context.** The number one use case for key–value databases such as Redis is the **cache**: storing the result of a slow query so as not to recompute it on every visit. Here is the mechanism with a simple dictionary.

```python
cache = {}
sql_query_count = 0

def channel_revenue(channel):
    global sql_query_count
    key = f"revenue:{channel}"
    if key in cache:                                   # "cache hit": immediate answer
        return cache[key]
    sql_query_count += 1                               # "cache miss": query the real database
    cache[key] = con.execute("SELECT ROUND(SUM(amount)) FROM orders WHERE channel = ?", (channel,)).fetchone()[0]
    return cache[key]

for channel in ["Website", "Website", "Shop", "Website", "Shop", "Social", "Website"]:
    print(f"{channel:10s}", channel_revenue(channel))
print("7 requests, SQL queries actually run:", sql_query_count)
```
<!--output-->
```text
Website    8807.0
Website    8807.0
Shop       8528.0
Website    8807.0
Shop       8528.0
Social     6764.0
Website    8807.0
7 requests, SQL queries actually run: 3
```

**Reading the result.** Seven requests, only three queries. The classic problem remains: **when does the cache expire?** If a new order arrives, the cached value becomes wrong.

**Your turn.** Add a time to live to each entry (store the time of writing with the value, and refuse values older than *n* seconds). What have you reimplemented? (Answer: Redis's `EX` parameter.)

## Exercises

*Try each exercise alone first (on paper, or by writing the query in your editor), then check by running it, and only then read the solution. ⭐ direct application, ⭐⭐ requires some reasoning, ⭐⭐⭐ synthesis.*

### Exercise 5.1 ⭐ — Keys and constraints (section 5.1)

The owner wants to record customers' **reviews** of products. A review has a number, is written by **one** customer about **one** product, on a date, with a score from 1 to 5 and an optional comment. A customer can leave **only one review per product**. (a) What is the primary key, and what are the foreign keys? (b) Write the `CREATE TABLE` with all the constraints. (c) Check that a valid review is accepted, and that three invalid reviews (a score of 6, a duplicate customer/product pair, a nonexistent product) are rejected.

### Exercise 5.2 ⭐ — Filtering (section 5.2)

How many orders **above \$100** were placed **in the shop** in **December 2025**? Display the three largest.

### Exercise 5.3 ⭐ — Aggregating and joining (section 5.2)

For each **customer city**, give the number of customers who have ordered, the number of orders, the revenue and the average order value, sorted by decreasing revenue. Which city has the best average order value? Is it also the one with the highest revenue?

### Exercise 5.4 ⭐⭐ — `HAVING`, outer join (section 5.2)

Which products sold **fewer than 40 units** over the year? For each, give the units sold and the revenue. Should the shop stop selling all these products?

### Exercise 5.5 ⭐⭐ — Anti-join (section 5.2)

The customers who live near the shop (**City H, City C, City A**) but have **never bought there** are a prime target for an invitation. List them in two different ways (`NOT EXISTS` and `LEFT JOIN ... IS NULL`), and check that both give the same number.

### Exercise 5.6 ⭐⭐ — `NULL` (section 5.2.7)

(a) For each city, what is the **percentage of customers whose phone number is filled in**? (b) An intern writes `WHERE referrer_id != 3` to count the customers **who were not referred by customer no. 3**. How many rows do they get? How many should they get? Correct the query.

### Exercise 5.7 ⭐⭐ — Dates, with a statistical eye (sections 5.2.7 and 3.4)

Which is the busiest **day of the week** (in number of orders and in revenue)? Is this difference between days significant, or is it noise? (Use a chi-square goodness-of-fit test, chapter 3.)

### Exercise 5.8 ⭐⭐⭐ — Window (section 5.3)

For **each category**, which product has the **highest revenue**?

### Exercise 5.9 ⭐⭐⭐ — CTEs and windows (section 5.3)

(a) What proportion of active customers has ordered **at least twice** (the repurchase rate)? (b) For these customers, compare the amount of their **first** order with that of their **last**: how many spend more at the end than at the beginning?

### Exercise 5.10 ⭐⭐⭐ — Recursion (section 5.3.6)

For the three customers with the most referrals (direct or not), compute the **number of members** in their network (not counting themselves) and the **total revenue from these members**. Who is the most profitable ambassador?

### Exercise 5.11 ⭐⭐⭐ — Functional dependencies (section 5.4)

The shop records its deliveries in a single table: `deliveries(delivery_id, order_id, carrier, carrier_phone, delivery_city, fee)`. Business rules: a delivery concerns one order, is handled by one carrier and goes to one city; a carrier has only one phone number; the **fee depends only on the delivery city** (one rate per city). (a) Write the functional dependencies. (b) Determine the key. (c) Is the table in 2NF? In 3NF? (d) Propose a decomposition into 3NF, and check it with the `closure` function of 5.4.2.

## Solutions

### Solution 5.1

(a) The primary key is `review_id`. The foreign keys are `customer_id` (to `customers`) and `product_id` (to `products`). The rule "one review per customer and per product" becomes a constraint `UNIQUE (customer_id, product_id)`: the pair is a **candidate key** in addition to `review_id`. (b) and (c):

```sql
CREATE TABLE ex_reviews (
    review_id    INTEGER PRIMARY KEY,
    customer_id  INTEGER NOT NULL REFERENCES customers(customer_id),
    product_id   INTEGER NOT NULL REFERENCES products(product_id),
    review_date  TEXT    NOT NULL,
    score        INTEGER NOT NULL CHECK (score BETWEEN 1 AND 5),
    comment      TEXT,
    UNIQUE (customer_id, product_id)
);
INSERT INTO ex_reviews VALUES (1, 2, 8, '2025-12-02', 5, 'Beautiful embroidery');
```

```python
attempts = {
    "score of 6":                 "INSERT INTO ex_reviews VALUES (2, 3, 8, '2025-12-03', 6, NULL)",
    "duplicate customer/product": "INSERT INTO ex_reviews VALUES (3, 2, 8, '2025-12-04', 4, NULL)",
    "nonexistent product":        "INSERT INTO ex_reviews VALUES (4, 2, 99, '2025-12-05', 4, NULL)",
}
for label, query in attempts.items():
    try:
        con.execute(query)
        print(f"{label:27s} -> accepted (!)")
    except sqlite3.IntegrityError as error:
        print(f"{label:27s} -> rejected: {error}")
print("reviews recorded:", con.execute("SELECT COUNT(*) FROM ex_reviews").fetchone()[0])
con.execute("DROP TABLE ex_reviews")
```
<!--output-->
```text
score of 6                  -> rejected: CHECK constraint failed: score BETWEEN 1 AND 5
duplicate customer/product  -> rejected: UNIQUE constraint failed: ex_reviews.customer_id, ex_reviews.product_id
nonexistent product         -> rejected: FOREIGN KEY constraint failed
reviews recorded: 1
```

The valid review is recorded, and the three others are each rejected by a different constraint (`CHECK`, `UNIQUE`, foreign key). The comment is optional: it is the only column that may be left empty.

### Solution 5.2

We filter on three conditions (`AND`); ISO dates compare like text (5.1.4): "from December 1" is enough, since the database stops on the 31st.

```sql
SELECT COUNT(*) AS order_count
FROM orders
WHERE channel = 'Shop' AND order_date >= '2025-12-01' AND amount > 100;
```
<!--output-->
```text
 order_count
           6
```

```sql
SELECT order_id, order_date, amount
FROM orders
WHERE channel = 'Shop' AND order_date >= '2025-12-01' AND amount > 100
ORDER BY amount DESC
LIMIT 3;
```
<!--output-->
```text
 order_id order_date  amount
      362 2025-12-16   208.8
      376 2025-12-22   147.6
      391 2025-12-29   128.5
```

### Solution 5.3

We need to join `customers` (the city) and `orders` (the amounts). To count *distinct customers*, use `COUNT(DISTINCT ...)`.

```sql
SELECT c.city,
       COUNT(DISTINCT c.customer_id)  AS active_customers,
       COUNT(*)                       AS orders,
       ROUND(SUM(o.amount))           AS revenue,
       ROUND(AVG(o.amount), 2)        AS average_order
FROM customers AS c
JOIN orders AS o ON o.customer_id = c.customer_id
GROUP BY c.city
ORDER BY revenue DESC;
```
<!--output-->
```text
  city  active_customers  orders  revenue  average_order
City A                13     100   6456.0          64.56
City C                 9      80   4619.0          57.73
City H                 9      49   3407.0          69.53
City G                 7      38   2200.0          57.89
City D                 6      41   2101.0          51.25
City F                 6      34   2043.0          60.09
City B                 8      31   1735.0          55.95
City E                 8      27   1538.0          56.96
```

City A leads in revenue (\$6,456) but not in average order value: **City H** has the best average (\$69.53), with far fewer orders (49 against 100). Revenue is the product *number of orders × average order value*: a high volume of small baskets can beat a low volume of large ones.

### Solution 5.4

`LEFT JOIN` so as not to lose a product that might have **never sold** (it would have 0 units, or `NULL`: see `COALESCE`). The filter on an aggregated value is written with `HAVING`.

```sql
SELECT p.name                                         AS product,
       COALESCE(SUM(l.quantity), 0)                   AS units,
       ROUND(COALESCE(SUM(l.quantity * l.unit_price), 0)) AS revenue
FROM products AS p
LEFT JOIN order_lines AS l ON l.product_id = p.product_id
GROUP BY p.product_id
HAVING COALESCE(SUM(l.quantity), 0) < 40
ORDER BY units;
```
<!--output-->
```text
          product  units  revenue
        Small rug     13   1593.0
Hand-painted vase     37   2411.0
       Silk scarf     37   2031.0
```

Three products. But **low volume does not mean low value**: the small rug, at \$120 each, sold only 13 units and yet brings in \$1,593, more than many products that sell well. The hand-painted vase and the silk scarf (37 units each) are even among the store's top products by revenue. Dropping them would be a mistake: the right indicator depends on the question (turnover, revenue, margin). None of our products went unsold.

### Solution 5.5

The `NOT EXISTS` version: we keep the customers from these cities for whom there is **no** order in the shop. The `LEFT JOIN` version: we join **only** the shop orders (the condition on the channel goes in the `ON`, not in the `WHERE`!), then keep those who have no partner.

```sql
SELECT c.customer_id, c.first_name, c.last_name, c.city
FROM customers AS c
WHERE c.city IN ('City H', 'City C', 'City A')
  AND NOT EXISTS (SELECT 1 FROM orders AS o
                  WHERE o.customer_id = c.customer_id AND o.channel = 'Shop')
ORDER BY c.customer_id;
```
<!--output-->
```text
 customer_id first_name last_name   city
          10        Lou    Miller City H
          20       Adam    Garcia City H
          28       Anna    Martin City A
          32       Theo      Reed City C
          55       Theo     Green City C
          65       Elsa     Green City H
          75       Lina     Green City C
          78       Leah     Kelly City H
```

```sql
SELECT COUNT(*) AS with_left_join
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id AND o.channel = 'Shop'
WHERE c.city IN ('City H', 'City C', 'City A')
  AND o.order_id IS NULL;
```
<!--output-->
```text
 with_left_join
              8
```

Eight customers, whichever method we use. If we had put `o.channel = 'Shop'` in the `WHERE`, the query would have removed precisely the rows "with no partner" (whose `o.channel` is `NULL`), and the result would have been empty: a textbook case from 5.2.7. Among these eight customers, some have **never** bought anything at all (like Lou Miller, the great ambassador of 5.3.6): for them, the invitation to the shop would lead to a first purchase.

### Solution 5.6

(a) `phone IS NOT NULL` is 1 or 0: its mean is the proportion of numbers filled in.

```sql
SELECT city,
       COUNT(*)                                  AS customers,
       SUM(phone IS NOT NULL)                    AS with_phone,
       ROUND(100.0 * AVG(phone IS NOT NULL), 1)  AS percentage
FROM customers
GROUP BY city
ORDER BY percentage DESC;
```
<!--output-->
```text
  city  customers  with_phone  percentage
City D          7           7       100.0
City B         11          11       100.0
City G         11          10        90.9
City F          7           6        85.7
City E         10           8        80.0
City H         11           8        72.7
City A         13           9        69.2
City C         10           6        60.0
```

The numbers are always filled in for City D and City B, but only 60% of the time for City C. (b) The comparison `!=` returns *unknown* when `referrer_id` is `NULL`: the 49 customers **with no referrer** are removed, although they were obviously not referred by customer no. 3.

```sql
SELECT (SELECT COUNT(*) FROM customers WHERE referrer_id != 3)                        AS naive,
       (SELECT COUNT(*) FROM customers WHERE referrer_id != 3 OR referrer_id IS NULL) AS corrected,
       (SELECT COUNT(*) FROM customers WHERE referrer_id = 3)                         AS referred_by_3,
       (SELECT COUNT(*) FROM customers WHERE referrer_id IS NULL)                     AS no_referrer;
```
<!--output-->
```text
 naive  corrected  referred_by_3  no_referrer
    30         79              1           49
```

The intern gets 30 rows, when there should be 79 (80 customers minus the only one referred by customer no. 3). The 49 with no referrer are missing; 30 + 49 = 79. You can also write `WHERE referrer_id IS NOT 3` (a SQLite operator that handles `NULL` properly) or `COALESCE(referrer_id, 0) != 3`.

### Solution 5.7

`strftime('%w', ...)` gives 0 for Sunday... 6 for Saturday; a `CASE` gives readable names.

```sql
SELECT CASE strftime('%w', order_date)
            WHEN '0' THEN 'Sunday'    WHEN '1' THEN 'Monday'   WHEN '2' THEN 'Tuesday'
            WHEN '3' THEN 'Wednesday' WHEN '4' THEN 'Thursday' WHEN '5' THEN 'Friday'
            ELSE 'Saturday' END                AS day,
       COUNT(*)                                AS orders,
       ROUND(SUM(amount))                      AS revenue
FROM orders
GROUP BY strftime('%w', order_date)
ORDER BY orders DESC, revenue DESC;
```
<!--output-->
```text
      day  orders  revenue
Wednesday      66   3722.0
   Monday      63   4071.0
   Friday      61   3794.0
   Sunday      56   3350.0
  Tuesday      54   3203.0
 Thursday      50   3319.0
 Saturday      50   2641.0
```

Wednesday leads in number of orders (66), Monday in revenue. But is the gap anything other than noise? A chi-square goodness-of-fit test (3.4) of the hypothesis "orders are spread **uniformly** over the seven days":

```python
from scipy import stats
counts = [r[0] for r in con.execute(
    "SELECT COUNT(*) FROM orders GROUP BY strftime('%w', order_date) ORDER BY strftime('%w', order_date)")]
chi2, p = stats.chisquare(counts)
print("counts (Sunday ... Saturday):", counts)
print(f"chi-square = {chi2:.2f}, p-value = {p:.3f}")
```
<!--output-->
```text
counts (Sunday ... Saturday): [56, 63, 54, 66, 50, 61, 50]
chi-square = 4.21, p-value = 0.648
```

With a p-value far above 5%, we **cannot reject** uniformity: the differences between days are compatible with pure chance. (That is only to be expected: these dates were simulated with no day-of-the-week effect.) The lesson: a ranking ("Wednesday is the best day") is not a discovery until it has been tested against chance.

### Solution 5.8

We first compute the revenue per product (CTE `per_product`), then a `RANK` per category, and keep only rank 1 (5.3.2).

```sql
WITH per_product AS (
    SELECT cat.name AS category, p.name AS product,
           ROUND(SUM(l.quantity * l.unit_price)) AS revenue
    FROM order_lines AS l
    JOIN products   AS p   ON p.product_id = l.product_id
    JOIN categories AS cat ON cat.category_id = p.category_id
    GROUP BY p.product_id
)
SELECT category, product, revenue
FROM (
    SELECT *, RANK() OVER (PARTITION BY category ORDER BY revenue DESC) AS position
    FROM per_product
)
WHERE position = 1
ORDER BY category;
```
<!--output-->
```text
 category           product  revenue
Cosmetics          Body oil   1128.0
  Jewelry       Silver ring   2638.0
  Pottery Hand-painted vase   2411.0
 Textiles        Silk scarf   2031.0
```

The silver ring dominates jewelry, the hand-painted vase pottery, the silk scarf textiles and the body oil cosmetics. (`RANK` would show two rows in the event of an exact tie; there is none here.)

### Solution 5.9

(a) An "active" customer is one with at least one order. (b) We number each customer's orders in both directions (ascending and descending `ROW_NUMBER`): the first order has rank 1 in ascending order, the last has rank 1 in descending order.

```sql
SELECT COUNT(*)                                         AS active_customers,
       SUM(n >= 2)                                      AS repeat_customers,
       ROUND(100.0 * SUM(n >= 2) / COUNT(*), 1)         AS repurchase_rate_pct
FROM (SELECT customer_id, COUNT(*) AS n FROM orders GROUP BY customer_id);
```
<!--output-->
```text
 active_customers  repeat_customers  repurchase_rate_pct
               66                58                 87.9
```

```sql
WITH numbered AS (
    SELECT customer_id, amount,
           ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date, order_id)           AS from_start,
           ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date DESC, order_id DESC) AS from_end,
           COUNT(*)     OVER (PARTITION BY customer_id)                                         AS order_count
    FROM orders
),
first_and_last AS (
    SELECT customer_id,
           MAX(CASE WHEN from_start = 1 THEN amount END) AS first_amount,
           MAX(CASE WHEN from_end   = 1 THEN amount END) AS last_amount
    FROM numbered
    WHERE order_count >= 2
    GROUP BY customer_id
)
SELECT COUNT(*)                          AS customers,
       SUM(last_amount > first_amount)   AS spend_more_at_the_end,
       ROUND(AVG(first_amount), 2)       AS mean_first,
       ROUND(AVG(last_amount), 2)        AS mean_last
FROM first_and_last;
```
<!--output-->
```text
 customers  spend_more_at_the_end  mean_first  mean_last
        58                     29       61.91       57.4
```

Of 66 active customers, 58 have ordered again at least once: a **repurchase rate of 87.9%**, which is excellent. Among them, exactly half (29 out of 58) spend more on their last order than on their first, and the mean amounts are close (\$61.91 against \$57.40): **no tendency** to spend more over time in these data (here again, a test comparing means, in the sense of chapter 3, would be needed before concluding that it is anything other than chance).

### Solution 5.10

A recursive CTE walks through the networks, keeping the **root** of each one as in 5.3.6. We leave the root itself (depth 0) out of the count and the revenue.

```sql
WITH RECURSIVE network(customer_id, root, depth) AS (
    SELECT customer_id, customer_id, 0 FROM customers WHERE referrer_id IS NULL
    UNION ALL
    SELECT c.customer_id, n.root, n.depth + 1
    FROM customers AS c JOIN network AS n ON c.referrer_id = n.customer_id
),
customer_revenue AS (
    SELECT customer_id, SUM(amount) AS revenue FROM orders GROUP BY customer_id
)
SELECT n.root,
       c.first_name || ' ' || c.last_name     AS ambassador,
       COUNT(*)                               AS members,
       ROUND(COALESCE(SUM(cr.revenue), 0), 2) AS member_revenue
FROM network AS n
JOIN customers AS c ON c.customer_id = n.root
LEFT JOIN customer_revenue AS cr ON cr.customer_id = n.customer_id
WHERE n.depth > 0
GROUP BY n.root
ORDER BY members DESC, member_revenue DESC
LIMIT 3;
```
<!--output-->
```text
 root  ambassador  members  member_revenue
   10  Lou Miller        5           808.2
    7 Paul Martin        4          2048.7
    1  Wes Harris        4          1117.0
```

The `LEFT JOIN` is essential: a member who has never ordered has no row in `customer_revenue`; with an ordinary `JOIN`, they would disappear from the member count. The three largest networks are those of Lou Miller (no. 10, 5 members), Paul Martin (no. 7, 4 members) and Wes Harris (no. 1, 4 members; ranked after Paul because ties are broken by revenue). The most **profitable** ambassador is **Paul Martin**: the four members of that network spent \$2,048.70, against \$1,117.00 for those of Wes Harris's and only \$808.20 for the five members of the largest network, Lou Miller's. So the **largest** network is not the most **profitable**: you have to measure what you want to optimize.

### Solution 5.11

(a) Dependencies:
- `delivery_id` $\to$ `order_id`, `carrier`, `delivery_city` (a delivery determines its order, its carrier and its destination);
- `carrier` $\to$ `carrier_phone`;
- `delivery_city` $\to$ `fee`.

(b) The closure of `delivery_id` contains all the attributes (it reaches `carrier_phone` through `carrier` and `fee` through `delivery_city`), and it is a single attribute: so it is **the key**. (c) **2NF**: yes, trivially, because the key consists of **a single** attribute (there can be no partial dependency). **3NF**: **no**, because two dependencies are **transitive**: `delivery_id` $\to$ `carrier` $\to$ `carrier_phone`, and `delivery_id` $\to$ `delivery_city` $\to$ `fee`. The concrete consequence: a carrier's phone number is repeated on all its deliveries, and a city's rate on every delivery to it (the anomalies of 5.4.1). (d) Decomposition: `deliveries(delivery_id, order_id, carrier, delivery_city)`, `carriers(carrier, carrier_phone)`, `rates(delivery_city, fee)`. A check by calculation:

```python
def closure(X, deps):
    """Attributes determined by X (fixed-point algorithm)."""
    res, changed = set(X), True
    while changed:
        changed = False
        for left, right in deps:
            if set(left) <= res and not set(right) <= res:
                res |= set(right)
                changed = True
    return res

deps = [
    (["delivery_id"],    ["order_id", "carrier", "delivery_city"]),
    (["carrier"],        ["carrier_phone"]),
    (["delivery_city"],  ["fee"]),
]
everything = {"delivery_id", "order_id", "carrier", "carrier_phone", "delivery_city", "fee"}
print("closure of {delivery_id}:", sorted(closure(["delivery_id"], deps)))
print("it is a key:", closure(["delivery_id"], deps) == everything)
```
<!--output-->
```text
closure of {delivery_id}: ['carrier', 'carrier_phone', 'delivery_city', 'delivery_id', 'fee', 'order_id']
it is a key: True
```

```python
# In each table of the decomposition, the key does determine all the table's columns.
decomposition = {
    "deliveries": ({"delivery_id", "order_id", "carrier", "delivery_city"}, {"delivery_id"}),
    "carriers":   ({"carrier", "carrier_phone"}, {"carrier"}),
    "rates":      ({"delivery_city", "fee"}, {"delivery_city"}),
}
for name, (attributes, key) in decomposition.items():
    print(f"{name:11s} key {sorted(key)} determines the whole table: {closure(key, deps) >= attributes}")
```
<!--output-->
```text
deliveries  key ['delivery_id'] determines the whole table: True
carriers    key ['carrier'] determines the whole table: True
rates       key ['delivery_city'] determines the whole table: True
```

In each table, the key determines all the other columns, and the two transitive dependencies have each been isolated in their own table (no dependency between non-key columns remains): the schema is in 3NF, and even in BCNF since the only determinant in each table is its key. The decomposition is **lossless** (Heath's theorem, 5.4.3): each split separates a determining attribute (`carrier`, `delivery_city`) from what it determines, and keeps it in the original table as a foreign key.


---

# Chapter 6: Working Tools — exercises and applications

> 🧭 This workbook chapter goes with chapter 6 of the book (Git, notebooks, command line, scripts, reproducibility). The **applications** work through, step by step and in full, the sessions that the book only sketches; the **exercises** (with solutions) let you practice on your own. Everything is typed in a **terminal** (Linux, macOS, Git Bash or WSL); the data file is `orders.csv`, in the folder that the variable `$DATA` points to (on your computer: the place where you put the book's `data/` folder). The Python examples run from the root of the volume. The outputs shown are the real ones.

```bash
mkdir -p ~/workshop
git config --global user.name "The owner"
git config --global user.email "owner@shop.example"
git config --global init.defaultBranch main
```


> 💡 **A reproducibility trick (not to be copied at home).** So that the Git hashes shown below are always the same, the date of every version is fixed artificially (variables `GIT_AUTHOR_DATE` and `GIT_COMMITTER_DATE`). On your computer, Git uses the clock: your hashes will be different, which does not matter at all.

## Applications

### Application 6.1 — A Git session from A to Z

**Goal.** Replay the whole life of a small repository: create it, photograph the work, compare, look inside a commit, undo mistakes, ignore files, label a version. *Section of the book: 6.1.*

**Step 1: a folder, a script, a repository.**

```bash
mkdir -p ~/workshop/shop
cd ~/workshop/shop
cp "$DATA/orders.csv" .
git init -q
cat > analysis.py <<'END'
import pandas as pd

df = pd.read_csv("orders.csv")
print("Number of orders:", len(df))
print("Average amount:", round(df["amount"].mean(), 2), "$")
END
python analysis.py
git status
```
<!--output-->
```text
Number of orders: 400
Average amount: 60.25 $
On branch main

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	analysis.py
	orders.csv

nothing added to commit but untracked files present (use "git add" to track)
```

Git sees two **untracked** files: it has noticed them but is not watching them yet. A reminder of the three areas: working folder → (`git add`) → staging area → (`git commit`) → repository.

**Step 2: two clean commits.** We record the script first, then the data, in two separate photos.

```bash
git add analysis.py
git status --short
git commit -q -m "First script: average order amount"
git add orders.csv
git commit -q -m "Add the data file (400 orders)"
git log --oneline
```
<!--output-->
```text
A  analysis.py
?? orders.csv
8d02a11 Add the data file (400 orders)
c15f678 First script: average order amount
```

`git status --short` shows one letter per file: `A` (added to the staging area) for `analysis.py`, `??` (untracked) for `orders.csv`. After the two commits, `git log --oneline` shows one line per version.

**Step 3: look inside a commit.** The hash of a blob is the SHA-1 of the string `blob`, the size of the content, a null character and the content: we compute it with Git, then by hand with `sha1sum`.

```bash
echo "hello" > hello.txt
git hash-object hello.txt
printf 'blob 6\0hello\n' | sha1sum
rm hello.txt
```
<!--output-->
```text
ce013625030ba8dba906f756967f9e9ca394464a
ce013625030ba8dba906f756967f9e9ca394464a  -
```

The two hashes are identical: Git simply hashes the content. Let us look at the last commit and its tree:

```bash
git cat-file -p HEAD
echo "---"
git cat-file -p 'HEAD^{tree}'
```
<!--output-->
```text
tree 264f4e4ae076764730ad3eab21128dc36ceaa744
parent c15f678c279e6a97895a742b3d1440be0eac1767
author The owner <owner@shop.example> 1772442000 +0100
committer The owner <owner@shop.example> 1772442000 +0100

Add the data file (400 orders)
---
100644 blob c49707727dc1f27c8443464f48647b476c542ae5	analysis.py
100644 blob 538b793b9106d3ad4aeb4881a5ca8b6bdd4ce17c	orders.csv
```

First we read the commit (hash of the tree, of the parent, author, message), then the tree: one line per file, with the mode, the type `blob`, the hash and the name.

**Step 4: the modify, compare, record cycle.** The owner wants the average amount by channel.

```bash
cat >> analysis.py <<'END'
print()
print("Average amount by channel:")
print(df.groupby("channel")["amount"].mean().round(2))
END
git status --short
git diff
```
<!--output-->
```text
 M analysis.py
diff --git a/analysis.py b/analysis.py
index c497077..3bfb9d3 100644
--- a/analysis.py
+++ b/analysis.py
@@ -3,3 +3,6 @@ import pandas as pd
 df = pd.read_csv("orders.csv")
 print("Number of orders:", len(df))
 print("Average amount:", round(df["amount"].mean(), 2), "$")
+print()
+print("Average amount by channel:")
+print(df.groupby("channel")["amount"].mean().round(2))
```

`git diff` shows the differences between the working folder and the last photo (`+`: line added; `-`: line deleted). Let us run the script, record, then reread the history with the detail of the files touched:

```bash
python analysis.py
git add analysis.py
git commit -q -m "Add average amount by channel"
git log --stat | head -n 12
git show --stat HEAD~1 | head -n 8
```
<!--output-->
```text
Number of orders: 400
Average amount: 60.25 $

Average amount by channel:
channel
Shop       74.81
Social     49.01
Website    59.50
Name: amount, dtype: float64
commit fa2fa4852097be505fe75a9f33a50055cfed52b6
Author: The owner <owner@shop.example>
Date:   Mon Mar 2 10:00:00 2026 +0100

    Add average amount by channel

 analysis.py | 3 +++
 1 file changed, 3 insertions(+)

commit 8d02a1106141876c68c3deb74e61845d7507e17b
Author: The owner <owner@shop.example>
Date:   Mon Mar 2 10:00:00 2026 +0100
commit 8d02a1106141876c68c3deb74e61845d7507e17b
Author: The owner <owner@shop.example>
Date:   Mon Mar 2 10:00:00 2026 +0100

    Add the data file (400 orders)

 orders.csv | 401 +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
 1 file changed, 401 insertions(+)
```

**Step 5: undoing a mistake, three situations.** *Situation 1: "I broke a file, I want the version from the last commit."* The owner, who is tired, erases the whole content of her script.

```bash
wc -c analysis.py
> analysis.py
wc -c analysis.py
python analysis.py
git restore analysis.py
wc -c analysis.py
python analysis.py | head -n 2
```
<!--output-->
```text
248 analysis.py
0 analysis.py
248 analysis.py
Number of orders: 400
Average amount: 60.25 $
```

`wc -c` counts the bytes. The line `> analysis.py` **empties** the file: 0 bytes, and the script no longer prints anything. `git restore` brings the file back to its state at the last commit. What Git has never photographed, it cannot find again: **small, frequent commits**.

*Situation 2: "I recorded a mistake; I have already shared it, or I want to keep a trace."* We cancel it with a **new commit** that does the opposite (`git revert`): the history stays intact.

```bash
echo 'print("TODO delete this line")' >> analysis.py
git commit -q -am "Forgotten debug line"
git revert --no-edit HEAD
git log --format='%h  %s'
python analysis.py | tail -n 1
```
<!--output-->
```text
[main 204b391] Revert "Forgotten debug line"
 Date: Mon Mar 2 10:00:00 2026 +0100
 1 file changed, 1 deletion(-)
204b391  Revert "Forgotten debug line"
d3b571f  Forgotten debug line
fa2fa48  Add average amount by channel
8d02a11  Add the data file (400 orders)
c15f678  First script: average order amount
Name: amount, dtype: float64
```

(The `-a` option of `commit` automatically adds all the **already tracked** files that were modified; check with `git status` first all the same.) The history contains the mistake *and* its cancellation, and the script is clean again.

*Situation 3: "I want to see the folder as it was at some past date."* We move temporarily through the history with `git switch --detach`, then come back.

```bash
git switch --detach HEAD~3 2>&1 | head -n 1
cat analysis.py
git switch main
```
<!--output-->
```text
HEAD is now at 8d02a11 Add the data file (400 orders)
import pandas as pd

df = pd.read_csv("orders.csv")
print("Number of orders:", len(df))
print("Average amount:", round(df["amount"].mean(), 2), "$")
Previous HEAD position was 8d02a11 Add the data file (400 orders)
Switched to branch 'main'
```

We see the script as it was, **without** the calculation by channel. You can look at the code and run it, but you should not work there (Git calls this state *detached HEAD*).

**Step 6: ignoring files.** Temporary files, the virtual environment and above all **secrets** have no place in the history.

```bash
mkdir -p .venv __pycache__
touch .venv/pyvenv.cfg __pycache__/analysis.cpython-313.pyc secrets.env
git status --short
cat > .gitignore <<'END'
# environment and temporary files
.venv/
__pycache__/
*.pyc
.ipynb_checkpoints/
# secrets: NEVER in Git
*.env
END
git status --short
```
<!--output-->
```text
?? .venv/
?? __pycache__/
?? secrets.env
?? .gitignore
```

After adding the `.gitignore`, only this file itself remains, which we **do want** to track (so that the whole team ignores the same things). `git check-ignore -v` explains why a file is ignored, and the last commands put a tag on the version and display it:

```bash
git add .gitignore
git commit -q -m "Add .gitignore"
git check-ignore -v secrets.env
git tag -a v1.0-bank-report -m "Version delivered to the bank (March 2026)"
git tag
git show --stat v1.0-bank-report | head -n 6
```
<!--output-->
```text
.gitignore:7:*.env	secrets.env
v1.0-bank-report
tag v1.0-bank-report
Tagger: The owner <owner@shop.example>
Date:   Mon Mar 2 10:00:00 2026 +0100

Version delivered to the bank (March 2026)
```

> ⚠️ **A committed secret is a lost secret.** Removing it in a later commit is not enough: it stays readable in the history. Put `.gitignore` in place **before** you create the secret file.

**Going further.** For each commit in this application, write a message you would understand six months from now; then try `git diff HEAD~1 HEAD` and `git diff --staged` after changing the script without committing it.

### Application 6.2 — Branches, merges and conflicts

**Goal.** Test an idea on a branch, merge (easy case, automatic case, conflicting case) and resolve a conflict by hand. *Follows on from application 6.1 (same repository `~/workshop/shop`). Section of the book: 6.1.8.*

**An experiment on a branch.** The owner wonders from what amount she should offer free shipping. She opens a dedicated branch.

```bash
cd ~/workshop/shop
git branch
git switch -c free-shipping
git branch
```
<!--output-->
```text
* main
Switched to a new branch 'free-shipping'
* free-shipping
  main
```

The star `*` marks the current branch. Let us work on it: we add a free shipping threshold and compute the share of orders concerned.

```bash
cat >> analysis.py <<'END'

THRESHOLD = 80  # free shipping threshold ($)
share = (df["amount"] >= THRESHOLD).mean()
print(f"Share of orders from ${THRESHOLD}: {share:.1%}")
END
python analysis.py | tail -n 2
git commit -q -am 'Free shipping threshold at $80'
git switch main
tail -n 3 analysis.py
```
<!--output-->
```text
Name: amount, dtype: float64
Share of orders from $80: 21.8%
Switched to branch 'main'
print()
print("Average amount by channel:")
print(df.groupby("channel")["amount"].mean().round(2))
```

(The commit message is in **single** quotes: inside double quotes, the terminal would take `$8` for a variable and replace it.) Back on `main`, the threshold lines have **disappeared** from the file, because they exist only on the branch. If you go back to the branch, everything returns.

**Easy merge: the fast-forward.** `main` has not moved since the branch was created: Git simply moves the `main` pointer forward (*fast-forward*).

```bash
git merge free-shipping
git log --oneline --graph | head -n 4
git branch -d free-shipping
```
<!--output-->
```text
Updating 118494d..af2653c
Fast-forward
 analysis.py | 4 ++++
 1 file changed, 4 insertions(+)
* af2653c Free shipping threshold at $80
* 118494d Add .gitignore
* 204b391 Revert "Forgotten debug line"
* d3b571f Forgotten debug line
Deleted branch free-shipping (was af2653c).
```

**Both have moved: automatic merge.** Sam tests a lower threshold (\$60) on a separate branch; the owner, in parallel on `main`, adds an average satisfaction.

```bash
git switch -c threshold-sam
sed -i 's/^THRESHOLD = 80.*/THRESHOLD = 60  # threshold proposed by Sam ($)/' analysis.py
git commit -q -am 'Threshold at $60 (proposed by Sam)'
git switch main
cat >> analysis.py <<'END'

print("Average satisfaction:", round(df["satisfaction"].mean(), 2))
END
git commit -q -am "Add average satisfaction"
git log --oneline --graph --all | head -n 4
```
<!--output-->
```text
Switched to a new branch 'threshold-sam'
Switched to branch 'main'
* 22696d4 Add average satisfaction
| * 0e0a1ae Threshold at $60 (proposed by Sam)
|/  
* af2653c Free shipping threshold at $80
```

The graph is shaped like a "Y": the two branches started from the same commit and each moved forward. Let us merge Sam's:

```bash
git merge --no-edit threshold-sam
git log --oneline --graph | head -n 5
python analysis.py | tail -n 3
```
<!--output-->
```text
Auto-merging analysis.py
Merge made by the 'ort' strategy.
 analysis.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
*   0b8437c Merge branch 'threshold-sam'
|\  
| * 0e0a1ae Threshold at $60 (proposed by Sam)
* | 22696d4 Add average satisfaction
|/  
Name: amount, dtype: float64
Share of orders from $60: 41.0%
Average satisfaction: 3.96
```

Git succeeded **automatically**: the two changes concerned different parts of the file. It created a **merge commit** with two parents. Python confirms that the script works and does apply both changes.

**A conflict.** A conflict arises when two branches change **the same line** in different ways. The owner wants a threshold of \$70, Sam wants \$65.

```bash
git switch -c threshold-owner
sed -i 's/^THRESHOLD = .*/THRESHOLD = 70  # threshold chosen by the owner ($)/' analysis.py
git commit -q -am 'Threshold at $70'
git switch main
sed -i 's/^THRESHOLD = .*/THRESHOLD = 65  # compromise from Sam ($)/' analysis.py
git commit -q -am 'Threshold at $65'
git merge --no-edit threshold-owner
```
<!--output-->
```text
Switched to a new branch 'threshold-owner'
Switched to branch 'main'
Auto-merging analysis.py
CONFLICT (content): Merge conflict in analysis.py
Automatic merge failed; fix conflicts and then commit the result.
```

Git stops: `CONFLICT (content)`. The repository is in the middle of a merge; let us look at the status, then at the file.

```bash
git status --short
grep -n -A6 '<<<<<<<' analysis.py
```
<!--output-->
```text
UU analysis.py
10:<<<<<<< HEAD
11-THRESHOLD = 65  # compromise from Sam ($)
12-=======
13-THRESHOLD = 70  # threshold chosen by the owner ($)
14->>>>>>> threshold-owner
15-share = (df["amount"] >= THRESHOLD).mean()
16-print(f"Share of orders from ${THRESHOLD}: {share:.1%}")
```

Git has written three **markers** around the disputed line: `<<<<<<< HEAD` (the version on the branch we are on: \$65), `=======` (separator) and `>>>>>>> threshold-owner` (the version being merged: \$70). Resolving the conflict means **editing the file** to keep only what you want (here, after discussion, \$70), deleting the markers, declaring the conflict settled with `git add`, and finishing with a commit.

```bash
sed -i '/^<<<<<<< /d; /^=======$/d; /^>>>>>>> /d; /^THRESHOLD = 65/d' analysis.py
grep -n '^THRESHOLD' analysis.py
python analysis.py | tail -n 3
git add analysis.py
git commit -q --no-edit
git log --oneline --graph | head -n 8
git branch -d threshold-sam threshold-owner
```
<!--output-->
```text
10:THRESHOLD = 70  # threshold chosen by the owner ($)
Name: amount, dtype: float64
Share of orders from $70: 29.2%
Average satisfaction: 3.96
*   ad6a58b Merge branch 'threshold-owner'
|\  
| * 6ab8543 Threshold at $70
* | 1389e57 Threshold at $65
|/  
*   0b8437c Merge branch 'threshold-sam'
|\  
| * 0e0a1ae Threshold at $60 (proposed by Sam)
Deleted branch threshold-sam (was 0e0a1ae).
Deleted branch threshold-owner (was 6ab8543).
```

(The long `sed` removes the three marker lines and the line with Sam's version. With an editor such as VS Code, you click "Accept Current Change" or "Accept Incoming Change"; the principle is identical.) Before you validate, **always run the code again**.

**Going further.** Provoke a second conflict, but this time resolve it by keeping **both** changes (for example two thresholds displayed side by side).

### Application 6.3 — A shared repository, simulated without the Internet

**Goal.** Understand `push`, `clone` and `pull` with a "remote" repository that is just another folder. *Follows on from application 6.2. Section of the book: 6.1.10.*

A remote repository is often *bare* (without a working folder, because nobody edits in it directly). The owner creates a shared repository and sends her work to it; Sam clones it.

```bash
cd ~/workshop
git init -q --bare shared-repo.git
cd shop
git remote add origin ~/workshop/shared-repo.git
git remote -v | sed "s|$HOME|~|"
git push -q -u origin main --tags 2>&1 | tail -n 3
cd ..
git clone -q shared-repo.git sam-copy
cd sam-copy
git config user.name "Sam"
git config user.email "sam@shop.example"
git log --oneline | wc -l
```
<!--output-->
```text
origin	~/workshop/shared-repo.git (fetch)
origin	~/workshop/shared-repo.git (push)
13
```

(The `sed` is only there to shorten the path to `~` for display; the two `git config` commands give this clone its own identity, as if Sam were working on another machine.) The last command counts the commits received: the owner's whole history, merges included. Sam works and sends the change; the owner retrieves it.

```bash
echo 'print("Social orders:", (df["channel"] == "Social").sum())' >> analysis.py
git commit -q -am "Add the number of Social orders"
git push -q origin main 2>&1 | tail -n 3
cd ../shop
git pull -q origin main 2>&1 | tail -n 3
git log --format='%an: %s' | head -n 3
python analysis.py | tail -n 1
```
<!--output-->
```text
Sam: Add the number of Social orders
The owner: Merge branch 'threshold-owner'
The owner: Threshold at $65
Social orders: 138
```

Each commit carries its author's name, and the script does display the new line. *With GitHub, the principle is the same* (an address of the form `git@github.com:name/repo.git`), plus the **pull request** for reviewing before merging (not run here: it takes an account and a connection).

**Going further.** Have the owner and Sam change the **same line** before the `pull`: what happens? Resolve the conflict as in application 6.2.

### Application 6.4 — A notebook: make it, run it, export it

**Goal.** See that a notebook is just a JSON file, run it from a program, then export it as a script, as Markdown and as HTML. *Sections of the book: 6.2.2 and 6.2.7.*

**Making the notebook.** Three cells: a title, the loading of the data, a calculation by channel.

```python
import json
import nbformat
from nbformat import v4 as nbf

nb = nbf.new_notebook()
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nb.cells = [
    nbf.new_markdown_cell("# Shop sales\nAverage order amount, by channel.", id="title"),
    nbf.new_code_cell("import pandas as pd\ndf = pd.read_csv('data/orders.csv')\ndf.shape", id="loading"),
    nbf.new_code_cell("df.groupby('channel')['amount'].mean().round(2)", id="by-channel"),
]
text = nbformat.writes(nb)
print(text[:700])
```
<!--output-->
```text
{
 "cells": [
  {
   "cell_type": "markdown",
   "id": "title",
   "metadata": {},
   "source": [
    "# Shop sales\n",
    "Average order amount, by channel."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "id": "loading",
   "metadata": {},
   "outputs": [],
   "source": [
    "import pandas as pd\n",
    "df = pd.read_csv('data/orders.csv')\n",
    "df.shape"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "id": "by-channel",
   "metadata": {},
   "outputs": [],
   "source": [
    "df.groupby('channel')['amount'].mean().round(2)"
   ]
  }
 ],
 "metadata": {
  "kernelspec": {
   "display_name": "Python 3",
   "language": "python",
   "name": "pyth
```

We recognize: a list of `cells`; for each cell, its `cell_type` (`markdown` or `code`), its `source`, and, for code cells, `execution_count` (empty as long as the cell has not run) and `outputs` (empty for now). Let us run it with `nbclient`, the library that drives a kernel from a program (this is what the "Run All" button does):

```python
from nbclient import NotebookClient

NotebookClient(nb, timeout=120, kernel_name="python3", record_timing=False,
               resources={"metadata": {"path": "."}}).execute()

for cell in nb.cells:
    if cell.cell_type == "code":
        print(f"[{cell.execution_count}] {cell.source.splitlines()[-1]}")
        for output in cell.outputs:
            print("     ->", output.output_type, ":", output.data["text/plain"].replace("\n", "\n        "))
```
<!--output-->
```text
[1] df.shape
     -> execute_result : (400, 4)
[2] df.groupby('channel')['amount'].mean().round(2)
     -> execute_result : channel
        Shop       74.81
        Social     49.01
        Website    59.50
        Name: amount, dtype: float64
```

Each code cell now carries its **execution number** and its **outputs**, recorded in the file. A chart would be stored under `image/png`, encoded as text: a notebook with many charts becomes bulky.

**Exporting.** `nbconvert` turns a notebook into other formats. First into a Python script (the code alone), then into a Markdown report:

```python
from nbconvert import PythonExporter, MarkdownExporter

script, _ = PythonExporter().from_notebook_node(nb)
print(script)
report, _ = MarkdownExporter().from_notebook_node(nb)
print(report.replace("```", "~~~"))   # ~~~ instead of backticks, for display in the workbook
```
<!--output-->
```text
#!/usr/bin/env python
# coding: utf-8

# # Shop sales
# Average order amount, by channel.

# In[1]:


import pandas as pd
df = pd.read_csv('data/orders.csv')
df.shape


# In[2]:


df.groupby('channel')['amount'].mean().round(2)


# Shop sales
Average order amount, by channel.


~~~python
import pandas as pd
df = pd.read_csv('data/orders.csv')
df.shape
~~~


    (400, 4)


~~~python
df.groupby('channel')['amount'].mean().round(2)
~~~


    channel
    Shop       74.81
    Social     49.01
    Website    59.50
    Name: amount, dtype: float64
```

The script contains the code of each cell, preceded by a comment `# In[1]:`; the Markdown text is turned into comments. The report contains the title, the code of each cell and its outputs. **On the command line**, with the `--execute` option, which first replays the whole notebook in a fresh kernel (the "Restart & Run All" rule, automated):

```bash
mkdir -p ~/workshop/notebook
cd ~/workshop/notebook
cp "$DATA/orders.csv" .
python - <<'END'
import nbformat
from nbformat import v4 as nbf
nb = nbf.new_notebook(cells=[
    nbf.new_markdown_cell("# Satisfaction by channel", id="a"),
    nbf.new_code_cell("import pandas as pd\ndf = pd.read_csv('orders.csv')\ndf.groupby('channel')['satisfaction'].mean().round(2)", id="b"),
])
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbformat.write(nb, "satisfaction.ipynb")
END
jupyter nbconvert --to markdown --execute satisfaction.ipynb 2>&1 | grep -v -i warning
sed 's/```/~~~/' satisfaction.md
```
<!--output-->
```text
[NbConvertApp] Converting notebook satisfaction.ipynb to markdown
[NbConvertApp] Writing 264 bytes to satisfaction.md
# Satisfaction by channel


~~~python
import pandas as pd
df = pd.read_csv('orders.csv')
df.groupby('channel')['satisfaction'].mean().round(2)
~~~


    channel
    Shop       4.49
    Social     3.72
    Website    3.79
    Name: satisfaction, dtype: float64
```

To get an HTML file, replace `markdown` with `html`; for a PDF, `--to pdf` also requires a LaTeX installation.

**Going further.** Add a cell that draws a histogram of the amounts: what happens to the size of the `.ipynb` file after it is run?

### Application 6.5 — Hidden state, the order detector and the output cleaner

**Goal.** Reproduce the main pitfall of notebooks (hidden state), then write two small tools: a detector of suspicious notebooks and a cleaner that removes outputs before a commit. *Follows on from application 6.4 (the notebook `nb` is reused). Sections of the book: 6.2.3, 6.2.4, 6.2.6.*

**Simulating a kernel.** A dictionary `memory` plays the kernel's memory, `run` plays the role of `Shift + Enter`. Three cells compute the price of an order: three items at \$50, 19% tax.

```python
memory = {}

def run(code):
    exec(code, memory)

cells = {
    "A": "unit_price = 50",
    "B": "total = unit_price * 3 * 1.19",
    "C": "print('Total with tax:', round(total, 2), '$')",
}
for name in "ABC":                      # normal run: A, then B, then C
    run(cells[name])
```
<!--output-->
```text
Total with tax: 178.5 $
```

The expected total is $50\times3\times1.19=178.5$ dollars. Now the owner corrects the price to \$80, reruns A, then C… and **forgets B**:

```python
cells["A"] = "unit_price = 80"
run(cells["A"])
run(cells["C"])                         # we rerun C, but not B!
```
<!--output-->
```text
Total with tax: 178.5 $
```

The total is **still \$178.50**: the variable `total` in memory dates from the old run of B. Here is what a clean run gives, on a fresh kernel:

```python
memory = {}
for name in "ABC":
    run(cells[name])
print("Check by hand:", 80 * 3 * 1.19)
```
<!--output-->
```text
Total with tax: 285.6 $
Check by hand: 285.59999999999997
```

The true total is **\$285.60**. (The check line shows `285.59999999999997`: the floating-point artifact seen in 1.5.) **Second example: the deleted cell.** The owner defines a discount in one cell, uses it further down, then deletes the discount cell "to tidy up": everything still works, until a colleague opens the notebook.

```python
memory = {}
run("discount = 0.10")                              # cell D, deleted later
run("discounted_price = 80 * (1 - discount)")       # cell E: uses the variable from D
print("discounted price (owner's kernel):", memory["discounted_price"])

memory = {}                                         # fresh kernel at a colleague's, without cell D
try:
    run("discounted_price = 80 * (1 - discount)")
except NameError as error:
    print("colleague: NameError:", error)
```
<!--output-->
```text
discounted price (owner's kernel): 72.0
colleague: NameError: name 'discount' is not defined
```

**The suspicious order detector.** A notebook run in one go, on a fresh kernel, shows `[1]`, `[2]`, `[3]`… with no gap or jump. Let us write a function that spots numbers out of order, cells that were never run and recorded errors.

```python
import copy

def audit(notebook):
    """Return the list of problems detected in a notebook that has already been run."""
    problems = []
    code = [c for c in notebook.cells if c.cell_type == "code"]
    counts = [c.execution_count for c in code]
    if any(n is None for n in counts):
        problems.append("at least one cell was never run")
    seen = [n for n in counts if n is not None]
    if seen != list(range(1, len(seen) + 1)):
        problems.append(f"execution numbers {counts}: not 1, 2, 3… (suspicious order or kernel)")
    if any(o.output_type == "error" for c in code for o in c.outputs):
        problems.append("an error is recorded in the outputs")
    return problems or ["OK: notebook run in order, without error"]
```

```python
print("owner's notebook     :", audit(nb))
suspicious = copy.deepcopy(nb)                # a "tampered" notebook: cells run out of order
suspicious.cells[1].execution_count = 3
suspicious.cells[2].execution_count = 1
print("tampered notebook    :", audit(suspicious))
```
<!--output-->
```text
owner's notebook     : ['OK: notebook run in order, without error']
tampered notebook    : ['execution numbers [3, 1]: not 1, 2, 3… (suspicious order or kernel)']
```

The detector does not *prove* that a notebook is reproducible (the only proof is to run it again), but it spots the blatant cases in a millisecond. **The output cleaner.** Since the outputs and the numbers are stored in the file, the slightest rerun changes dozens of lines: we keep only the sources in Git.

```python
def clean(notebook):
    """Copy of the notebook without outputs or execution numbers."""
    cleaned = copy.deepcopy(notebook)
    for c in cleaned.cells:
        if c.cell_type == "code":
            c.outputs = []
            c.execution_count = None
    return cleaned

full, cleaned = nbformat.writes(nb), nbformat.writes(clean(nb))
print("lines of JSON with outputs   :", full.count("\n"))
print("lines of JSON without outputs:", cleaned.count("\n"))
cell = json.loads(cleaned)["cells"][2]
print("cell 3 after cleaning:", cell["execution_count"], cell["outputs"])
```
<!--output-->
```text
lines of JSON with outputs   : 81
lines of JSON without outputs: 55
cell 3 after cleaning: None []
```

In practice, the `nbstripout` tool does this cleaning automatically at each commit. **Going further.** Extend `audit` to flag a notebook whose last code cell has no output, or in which a cell contains an absolute path (for example a string that starts with `/home/`).

### Application 6.6 — Exploring a file with the terminal's tools

**Goal.** Find your way around a folder tree, read a CSV without opening it, query the data with `grep`, `cut`, `sort`, `uniq` and `awk`, and save results by redirection. *Sections of the book: 6.3.1 to 6.3.4.*

**A well-organized project.** The raw data is never modified, the notebooks explore, `src` contains the reusable code, `reports` receives the results.

```bash
cd ~/workshop
mkdir -p sales-study/{data,notebooks,src,reports}
cd sales-study
cp "$DATA/orders.csv" data/
touch README.md src/tools.py
pwd | sed "s|^$HOME|~|"
ls
find . -not -name '.' | sort
```
<!--output-->
```text
~/workshop/sales-study
README.md
data
notebooks
reports
src
./README.md
./data
./data/orders.csv
./notebooks
./reports
./src
./src/tools.py
```

The syntax `{a,b,c}` is a **brace expansion**. To **move, rename, delete**:

```bash
mv README.md GUIDE.md             # rename
mv GUIDE.md README.md             # and back again
cp -r reports reports-copy        # copy a whole folder (-r: recursive)
rm -r reports-copy                # delete a folder and its contents (no trash can!)
ls
```
<!--output-->
```text
README.md
data
notebooks
reports
src
```

**Reading a file.**

```bash
cd data
head -n 5 orders.csv
echo "..."
tail -n 3 orders.csv
wc -l orders.csv
```
<!--output-->
```text
channel,amount,delivery_days,satisfaction
Shop,44.8,0,4
Website,34.5,2,4
Social,88.2,5,4
Social,30.1,4,4
...
Website,62.6,4,3
Social,37.5,3,4
Website,31.4,4,4
401 orders.csv
```

**Querying the data.** How many orders come from social media? How many from each channel? What are the three largest?

```bash
grep -c Social orders.csv
tail -n +2 orders.csv | cut -d, -f1 | sort | uniq -c | sort -rn
tail -n +2 orders.csv | sort -t, -k2 -n -r | head -n 3
```
<!--output-->
```text
138
    148 Website
    138 Social
    114 Shop
Website,255.7,4,3
Website,243.8,5,3
Website,217.1,7,4
```

The pipeline on the second line: `tail -n +2` removes the header, `cut -d, -f1` keeps the channel column, `sort` groups, `uniq -c` counts, `sort -rn` ranks. The third line sorts on the 2nd column (`-k2`), numerically (`-n`), from largest to smallest (`-r`): the largest order reaches the maximum seen with `describe()` in chapter 3. For the average amount, we have to calculate, which is what `awk` does: `$2` stands for the 2nd column, `NR` for the line number.

```bash
awk -F, 'NR > 1 { sum += $2; n++ } END { printf "average amount: $%.2f over %d orders\n", sum/n, n }' orders.csv
awk -F, 'NR > 1 { sum[$1] += $2; n[$1]++ }
         END { for (channel in n) printf "%-10s %.2f\n", channel, sum[channel]/n[channel] }' orders.csv | sort
```
<!--output-->
```text
average amount: $60.25 over 400 orders
Shop       74.81
Social     49.01
Website    59.50
```

The second command computes an average **by channel** thanks to an associative array (the equivalent of a Python dictionary): pandas gives the same three averages with `df.groupby("channel")["amount"].mean()`.

**Redirecting to files.** `>` overwrites, `>>` appends, `2>` captures the error messages; `$?` gives the exit code of the last command (0: success).

```bash
cd ..
tail -n +2 data/orders.csv | cut -d, -f1 | sort | uniq -c > reports/orders-by-channel.txt
echo "# generated from the command line" >> reports/orders-by-channel.txt
cat reports/orders-by-channel.txt

ls data/nonexistent.csv 2> reports/errors.txt
echo "exit code: $?"
cat reports/errors.txt
```
<!--output-->
```text
    114 Shop
    138 Social
    148 Website
# generated from the command line
exit code: 2
ls: cannot access 'data/nonexistent.csv': No such file or directory
```

**Going further.** Using only terminal tools, write the list of orders over \$150 delivered in more than 5 days (columns 2 and 3), then count them.

### Application 6.7 — A command-line tool, with its exit codes

**Goal.** Write a Python script that takes a file as an argument and respects the exit code convention (0: success; nonzero: error). *Follows on from application 6.6. Section of the book: 6.3.5.*

The arguments typed after the script's name are in the list `sys.argv` (`sys.argv[0]` is the name of the script).

```bash
cat > src/summary.py <<'END'
"""Quick summary of a CSV file: python src/summary.py file.csv"""
import sys
import pandas as pd

if len(sys.argv) != 2:
    print("usage: python src/summary.py file.csv")
    sys.exit(2)

try:
    df = pd.read_csv(sys.argv[1])
except FileNotFoundError:
    print(f"file not found: {sys.argv[1]}")
    sys.exit(1)

print(f"{len(df)} rows, {df.shape[1]} columns")
print(df.describe().loc[["mean", "min", "max"]].round(2))
END
python src/summary.py data/orders.csv
echo "exit code: $?"
python src/summary.py data/missing.csv
echo "exit code: $?"
python src/summary.py
echo "exit code: $?"
```
<!--output-->
```text
400 rows, 4 columns
      amount  delivery_days  satisfaction
mean   60.25           3.29          3.96
min     8.60           0.00          1.00
max   255.70          13.00          5.00
exit code: 0
file not found: data/missing.csv
exit code: 1
usage: python src/summary.py file.csv
exit code: 2
```

The script returns **0** when all is well, **1** for a missing file, **2** for incorrect usage. These codes let other programs chain the steps automatically and stop cleanly if there is a problem. **Going further.** Add an optional argument giving the name of the column to summarize, and an exit code 3 if that column does not exist.

### Application 6.8 — Shell scripts and a small pipeline

**Goal.** Write a shell script with arguments, a test, a loop and command substitution, chain it with the Python script, and measure what `set -e` brings. *Follows on from application 6.7. Sections of the book: 6.4.1 and 6.4.2.*

**A first script.** It shows, for a file of orders, the number of orders by channel and their share. We write it in two parts (`>` creates the file, `>>` appends the rest).

```bash
mkdir -p scripts
cat > scripts/report.sh <<'END'
#!/usr/bin/env bash
# report.sh: number of orders by channel, with their share
# usage: bash scripts/report.sh data/orders.csv
set -euo pipefail

if [ "$#" -ne 1 ]; then
    echo "usage: $0 file.csv" >&2
    exit 2
fi
file="$1"
if [ ! -f "$file" ]; then
    echo "file not found: $file" >&2
    exit 1
fi
END
```

Second half of the script: the calculation and the loop over the channels.

```bash
cat >> scripts/report.sh <<'END'

total=$(( $(wc -l < "$file") - 1 ))
echo "== Report on $file ($total orders) =="
for channel in Shop Social Website; do
    n=$(grep -c "^$channel," "$file")
    share=$(awk -v n="$n" -v t="$total" 'BEGIN { printf "%.1f", 100 * n / t }')
    echo "  $channel: $n orders ($share%)"
done
END
bash scripts/report.sh data/orders.csv
```
<!--output-->
```text
== Report on data/orders.csv (400 orders) ==
  Shop: 114 orders (28.5%)
  Social: 138 orders (34.5%)
  Website: 148 orders (37.0%)
```

Reread the script: the **shebang** (`#!/usr/bin/env bash`) says which program to run it with; `set -euo pipefail` is the seat belt (`-e`: stop at the first error; `-u`: refuse a variable that was never defined; `-o pipefail`: make a pipeline fail if any of its commands fails); `$#` is the number of arguments, `>&2` writes to standard error; `$(( … ))` does integer arithmetic; `awk` computes the percentage (the shell cannot handle decimals). We can make the script executable and test its safeguards:

```bash
chmod +x scripts/report.sh
./scripts/report.sh data/orders.csv | head -n 2
bash scripts/report.sh data/missing.csv
echo "exit code: $?"
bash scripts/report.sh
echo "exit code: $?"
```
<!--output-->
```text
== Report on data/orders.csv (400 orders) ==
  Shop: 114 orders (28.5%)
file not found: data/missing.csv
exit code: 1
usage: scripts/report.sh file.csv
exit code: 2
```

**A loop over files.** Let us split the data file into one file per channel, copying the header into each. The `*` is a **wildcard** that stands for all the files matching a pattern.

```bash
mkdir -p data/by-channel
for channel in Shop Social Website; do
    (head -n 1 data/orders.csv; grep "^$channel," data/orders.csv) > "data/by-channel/$channel.csv"
done
wc -l data/by-channel/*.csv
```
<!--output-->
```text
 115 data/by-channel/Shop.csv
 139 data/by-channel/Social.csv
 149 data/by-channel/Website.csv
 403 total
```

Each file has one line more than its number of orders (the header); the total is therefore 400 orders + 3 headers.

**A small pipeline.** A real project is a chain of steps. This script calls the shell script, then the Python program from application 6.7.

```bash
cat > scripts/pipeline.sh <<'END'
#!/usr/bin/env bash
set -euo pipefail
echo "[1/3] count by channel"
bash scripts/report.sh "$1" > reports/report.txt
echo "[2/3] summary of the numeric columns"
python src/summary.py "$1" >> reports/report.txt
echo "[3/3] done: report in reports/report.txt"
END
bash scripts/pipeline.sh data/orders.csv
cat reports/report.txt
```
<!--output-->
```text
[1/3] count by channel
[2/3] summary of the numeric columns
[3/3] done: report in reports/report.txt
== Report on data/orders.csv (400 orders) ==
  Shop: 114 orders (28.5%)
  Social: 138 orders (34.5%)
  Website: 148 orders (37.0%)
400 rows, 4 columns
      amount  delivery_days  satisfaction
mean   60.25           3.29          3.96
min     8.60           0.00          1.00
max   255.70          13.00          5.00
```

**Failing loudly.** What happens when the data cannot be found, **with** and then **without** the seat belt (a copy of the script from which the `set` line is removed)?

```bash
echo "--- with set -euo pipefail ---"
bash scripts/pipeline.sh data/missing.csv
echo "exit code: $?"
echo
echo "--- without set -e (careless script) ---"
sed '/^set -euo/d' scripts/pipeline.sh > scripts/pipeline-careless.sh
bash scripts/pipeline-careless.sh data/missing.csv
echo "exit code: $?"
```
<!--output-->
```text
--- with set -euo pipefail ---
[1/3] count by channel
file not found: data/missing.csv
exit code: 1

--- without set -e (careless script) ---
[1/3] count by channel
file not found: data/missing.csv
[2/3] summary of the numeric columns
[3/3] done: report in reports/report.txt
exit code: 0
```

With `set -e`, the script stops dead at the first failing step and returns an error code. Without it, the script carries on, announces "done" and returns code 0 (success!) even though **nothing was computed**: the worst possible scenario. **A script that fails must fail loudly.** **Going further.** Add a fourth step to the pipeline that checks that `reports/report.txt` is not empty, and test it by simulating a failure of step 2.

### Application 6.9 — Virtual environments: two worlds on one machine

**Goal.** Create a virtual environment, install a library in it, pin the versions, rebuild the environment elsewhere, and make two versions of the same library coexist. *This application downloads a small package (`tabulate`): it needs a connection. Follows on from application 6.8. Sections of the book: 6.3.6 and 6.4.4.*

```bash
cd ~/workshop/sales-study
python -m venv .venv
source .venv/bin/activate
python -c "import sys; print('virtual environment active:', sys.prefix != sys.base_prefix)"
pip list 2>/dev/null
```
<!--output-->
```text
virtual environment active: True
Package Version
------- -------
pip     25.0
```

The environment is **blank**: it contains only `pip` itself. Let us install a small library, `tabulate` (which formats tables as text), and check that it works:

```bash
pip install --quiet tabulate 2>&1 | grep -v -i -E "notice|warning"
python -c "from tabulate import tabulate; print(tabulate([['Shop', 74.81], ['Social', 49.01], ['Website', 59.5]], headers=['channel', 'average amount'], floatfmt='.2f'))"
pip freeze
pip freeze > requirements.txt
cat requirements.txt
deactivate
```
<!--output-->
```text
channel      average amount
---------  ----------------
Shop                  74.81
Social                49.01
Website               59.50
tabulate==0.10.0
tabulate==0.10.0
```

`pip freeze` lists what is installed with the **exact versions**: this is the key to reproducibility. Anyone who receives the project rebuilds **the same environment** in three commands:

```bash
python -m venv .venv-colleague
source .venv-colleague/bin/activate
pip install --quiet -r requirements.txt 2>&1 | grep -v -i -E "notice|warning"
pip freeze
deactivate
```
<!--output-->
```text
tabulate==0.10.0
```

The list obtained is **identical**. **Two versions of the same library.** Let us create another environment, `.venv-old`, with an older version requested with `==`; the two coexist without getting in each other's way (here we call each environment's `pip` directly, without activating it: it is equivalent, and very handy in a script).

```bash
python -m venv .venv-old
.venv-old/bin/pip install --quiet "tabulate==0.8.10" 2>&1 | grep -v -i -E "notice|warning"
echo "old project:"
.venv-old/bin/pip freeze
echo "recent project:"
.venv/bin/pip freeze
```
<!--output-->
```text
old project:
tabulate==0.8.10
recent project:
tabulate==0.10.0
```

**Going further.** Write a `requirements.txt` by hand that accepts any 0.9.x version of `tabulate` (written `>=0.9,<0.10`) and check what `pip install -r` installs.

### Application 6.10 — A reproducible report, from Markdown to PDF, with `make`

**Goal.** Put the tools together: random seeds, record of the environment, a report whose numbers are computed, conversion with Pandoc, `Makefile`, checksum of the data. *Follows on from application 6.9. Sections of the book: 6.5.2 to 6.5.5 and 6.5.8.*

**Seeds.** Without a seed, two runs give different draws; with the same seed, identical draws.

```python
import numpy as np
import pandas as pd

amounts = pd.read_csv("data/orders.csv")["amount"].to_numpy()

def sample_mean(rng, size=10):
    return amounts[rng.choice(len(amounts), size=size, replace=False)].mean()

a = sample_mean(np.random.default_rng())
b = sample_mean(np.random.default_rng())
print("no seed, two runs identical?", a == b)
c = sample_mean(np.random.default_rng(42))
d = sample_mean(np.random.default_rng(42))
print("seed 42 twice:", round(c, 2), "and", round(d, 2), "-> identical?", c == d)
```
<!--output-->
```text
no seed, two runs identical? False
seed 42 twice: 46.55 and 46.55 -> identical? True
```

The seed serves to **freeze** a run, not to improve it. To check that a result is not an accident of the seed, we look at it for **several seeds**:

```python
means = [sample_mean(np.random.default_rng(seed)) for seed in range(1, 9)]
print("means for seeds 1 to 8      :", [round(float(m), 1) for m in means])
print("true mean of the population :", round(amounts.mean(), 2))
```
<!--output-->
```text
means for seeds 1 to 8      : [54.1, 60.5, 45.2, 63.4, 71.8, 73.3, 59.5, 43.3]
true mean of the population : 60.25
```

**Recording the environment.** At the end of a report, we can print what was actually used:

```python
import sys
import importlib.metadata as meta

def environment_record(packages=("numpy", "pandas", "scipy", "matplotlib")):
    lines = [f"Python {sys.version.split()[0]}"]
    lines += [f"{p} {meta.version(p)}" for p in packages]
    return lines

print("\n".join(environment_record()))
```
<!--output-->
```text
Python 3.13.3
numpy 2.5.3
pandas 3.0.6
scipy 1.18.1
matplotlib 3.11.2
```

**A report that builds itself.** A Python program **writes** a Markdown document, inserting the computed numbers into it (no hard-coded number). We write it in two parts.

```bash
cd ~/workshop/sales-study
cat > src/make_report.py <<'END'
"""Write a Markdown report to standard output: python src/make_report.py orders.csv"""
import sys
import numpy as np
import pandas as pd

def num(x, decimals=2):
    """Number in the report's format: comma for thousands, fixed number of decimals."""
    return f"{x:,.{decimals}f}"

df = pd.read_csv(sys.argv[1])
n = len(df)
a = df["amount"]
margin = 1.96 * a.std() / np.sqrt(n)          # half-width of the 95% confidence interval
by_channel = df.groupby("channel")["amount"].agg(["count", "mean"]).sort_index()
END
```

Second half of the program: writing the document, in Markdown.

```bash
cat >> src/make_report.py <<'END'

print("---")
print('title: "The shop\'s sales"')
print("lang: en")
print("---")
print()
print(f"The file contains **{n} orders**. The average amount is **${num(a.mean())}** "
      f"(95% confidence interval: from ${num(a.mean() - margin)} to ${num(a.mean() + margin)}), "
      f"and the median **${num(a.median())}**.")
print()
print("The interval is computed as $\\bar{x} \\pm 1.96\\,\\frac{s}{\\sqrt{n}}$.")
print()
print("| Channel | Orders | Average amount ($) |")
print("|:--------|-------:|-------------------:|")
for channel, row in by_channel.iterrows():
    print(f"| {channel} | {int(row['count'])} | {num(row['mean'])} |")
print()
print(f"The channel with the highest average order value is **{by_channel['mean'].idxmax()}**.")
END
python src/make_report.py data/orders.csv > reports/sales-report.md
cat reports/sales-report.md
```
<!--output-->
```text
---
title: "The shop's sales"
lang: en
---

The file contains **400 orders**. The average amount is **$60.25** (95% confidence interval: from $56.52 to $63.97), and the median **$51.00**.

The interval is computed as $\bar{x} \pm 1.96\,\frac{s}{\sqrt{n}}$.

| Channel | Orders | Average amount ($) |
|:--------|-------:|-------------------:|
| Shop | 114 | 74.81 |
| Social | 138 | 49.01 |
| Website | 148 | 59.50 |

The channel with the highest average order value is **Shop**.
```

(The double backslashes `\\` in the program are Python escapes that produce a single backslash `\` in the LaTeX formula.) **Pandoc** converts the Markdown to HTML, to plain text, to PDF:

```bash
pandoc --standalone --mathml reports/sales-report.md -o reports/sales-report.html
pandoc reports/sales-report.md -t plain | head -n 14
pandoc reports/sales-report.md -o reports/sales-report.pdf --pdf-engine=xelatex
head -c 5 reports/sales-report.pdf; echo
```
<!--output-->
```text
[WARNING] Could not convert TeX math \bar{x} \pm 1.96\,\frac{s}{\sqrt{n}}, rendering as TeX
The file contains 400 orders. The average amount is $60.25 (95%
confidence interval: from $56.52 to $63.97), and the median $51.00.

The interval is computed as $\bar{x} \pm 1.96\,\frac{s}{\sqrt{n}}$.

  Channel     Orders   Average amount ($)
  --------- -------- --------------------
  Shop           114                74.81
  Social         138                49.01
  Website        148                59.50

The channel with the highest average order value is Shop.
%PDF-
```

Pandoc **warns** (`[WARNING]`) that it cannot write a fraction in plain text and leaves the formula in LaTeX: this is normal. The first five bytes of the PDF are `%PDF-`, the signature of the format. **`make`: redo only what has changed.** In a `Makefile`, we describe rules of the form *target: dependencies*, followed by the command; `make` compares the modification dates. (The commands must be indented with a **real tab**; we write `<TAB>`, then a `sed` replaces it.)

```bash
cat > Makefile <<'END'
.PHONY: all clean

all: reports/sales-report.html

reports/sales-report.md: data/orders.csv src/make_report.py
<TAB>python src/make_report.py data/orders.csv > $@

reports/sales-report.html: reports/sales-report.md
<TAB>pandoc --standalone --mathml $< -o $@

clean:
<TAB>rm -f reports/sales-report.md reports/sales-report.html
END
sed -i 's/^<TAB>/\t/' Makefile
make clean
make
echo "--- second call, nothing has changed ---"
make
echo "--- we touch the data file ---"
touch data/orders.csv
make
```
<!--output-->
```text
rm -f reports/sales-report.md reports/sales-report.html
python src/make_report.py data/orders.csv > reports/sales-report.md
pandoc --standalone --mathml reports/sales-report.md -o reports/sales-report.html
--- second call, nothing has changed ---
make: Nothing to be done for 'all'.
--- we touch the data file ---
python src/make_report.py data/orders.csv > reports/sales-report.md
pandoc --standalone --mathml reports/sales-report.md -o reports/sales-report.html
```

In the commands, `$@` stands for the target, `$<` for the first dependency. The first `make` redoes **both** steps, the second answers that there is **nothing to do**, and when we "touch" the data, both steps run again. **A checksum of the data.** We compute the one for `orders.csv`, we note it, and anyone can verify it; a typo sets off the alarm before the analysis even starts.

```bash
sha256sum data/orders.csv > data/CHECKSUMS.sha256
cat data/CHECKSUMS.sha256
sha256sum -c data/CHECKSUMS.sha256
echo "--- a typo slips into the file ---"
sed -i '2s/44.8/448.0/' data/orders.csv
sha256sum -c data/CHECKSUMS.sha256 || echo "ALERT: the data has been modified"
sed -i '2s/448.0/44.8/' data/orders.csv
sha256sum -c data/CHECKSUMS.sha256
```
<!--output-->
```text
2826b2c5607f43d658fedee31515126093c26597979087f8aba5e5ebb483e70b  data/orders.csv
data/orders.csv: OK
--- a typo slips into the file ---
data/orders.csv: FAILED
sha256sum: WARNING: 1 computed checksum did NOT match
ALERT: the data has been modified
data/orders.csv: OK
```

**Going further.** Add a `check` target to the `Makefile` that verifies the checksum of the data, and make the report depend on that target: `make` must then refuse to build a report on altered data.

### Application 6.11 — R Markdown and LaTeX

**Goal.** Compile a real R Markdown dynamic document (the text and the numbers are born of the same code), then a tiny LaTeX document. *Sections of the book: 6.5.6 and 6.5.7.*

R Markdown mixes Markdown text and code blocks. Since the format uses the same triple backticks as this workbook, we write the blocks with tildes `~~~`, and a `sed` replaces them before compilation. The document computes the average satisfaction for delivered orders, separating fast deliveries (3 days or less) from the others.

```bash
mkdir -p ~/workshop/rmd-study
cd ~/workshop/rmd-study
cp "$DATA/orders.csv" .
cat > report.Rmd <<'END'
---
title: "Satisfaction of the shop's customers"
output: html_document
---

Here is the link between the delivery time and the satisfaction score.

~~~{r}
d <- read.csv("orders.csv")
d <- d[d$channel != "Shop", ]        # keep only the delivered orders
tapply(d$satisfaction, d$delivery_days <= 3, mean)
~~~

The average satisfaction for delivered orders is **`r round(mean(d$satisfaction), 2)`**
over `r nrow(d)` orders.
END
sed -i 's/^~~~{r}$/```{r}/; s/^~~~$/```/' report.Rmd
Rscript -e 'rmarkdown::render("report.Rmd", quiet = TRUE)'
ls
pandoc report.html -t plain
```
<!--output-->
```text
orders.csv
report.Rmd
report.html
Satisfaction of the shop’s customers

Here is the link between the delivery time and the satisfaction score.

    d <- read.csv("orders.csv")
    d <- d[d$channel != "Shop", ]        # keep only the delivered orders
    tapply(d$satisfaction, d$delivery_days <= 3, mean)

    ##    FALSE     TRUE 
    ## 3.631313 4.034091

The average satisfaction for delivered orders is 3.76 over 286 orders.
```

The number in the text (the expression `r round(…)` written between backticks, in the middle of the sentence) is **computed** at compile time, and the code block is run with its output inserted below it (the `##` lines). `FALSE` corresponds to deliveries of more than 3 days, `TRUE` to deliveries of 3 days or less: customers served quickly are more satisfied. Notice one detail: in the block, R shows the means with six decimals, whereas our Python report in application 6.10 kept two thanks to its `num()` function. **LaTeX** is the language that formats the book's formulas. Let us compile a tiny document:

```bash
mkdir -p ~/workshop/mini-latex
cd ~/workshop/mini-latex
cat > mini.tex <<'END'
\documentclass{article}
\usepackage{fontspec}
\usepackage{amsmath}
\usepackage[english]{babel}
\begin{document}
\section*{Confidence interval}
For a sample of size $n$, with mean $\bar{x}$ and standard deviation $s$,
the 95\% confidence interval for the mean is
\[
  \bar{x} \;\pm\; 1.96\,\frac{s}{\sqrt{n}} .
\]
\end{document}
END
xelatex -interaction=nonstopmode -halt-on-error mini.tex > compilation.log 2>&1
echo "exit code: $?"
head -c 5 mini.pdf; echo
```
<!--output-->
```text
exit code: 0
%PDF-
```

Exit code 0 indicates that the compilation succeeded, and `mini.pdf` does start with `%PDF-`. If an error occurs (a forgotten brace), `xelatex` stops and the reason is in `compilation.log`. **Going further.** Add the formula of the sample standard deviation to the LaTeX document, then deliberately provoke an error (one brace missing) and find it in the log.

## Exercises

> 🧭 First try on your own (typing the commands in a real terminal!), then check, and only after that read the solution. ⭐ = direct application, ⭐⭐ = reasoning, ⭐⭐⭐ = synthesis. The exercises use a fresh working folder, `~/workshop/exercises`, and the file `orders.csv`.

### Exercise 6.1 ⭐ — Finding your way around (section 6.3)

Create the folder `shop-project` containing two subfolders, `data` and `src`, copy `orders.csv` there (into `data`), then (a) display the tree you created, (b) display the **last three** lines of the file, (c) count its lines.

### Exercise 6.2 ⭐ — Pipes (section 6.3)

How many orders received each of the satisfaction scores (1 to 5)? Answer with **a single line** of commands chained with pipes, then check with pandas.

### Exercise 6.3 ⭐ — First steps with Git (section 6.1)

In a new repository `journal`, create a file `notes.txt` containing the line "Hypothesis: Social orders are smaller." and record it (commit 1). Add a second line "Test to do: compare the averages by channel." and record it (commit 2). Then, by accident, you delete `notes.txt` with `rm`. Get it back **without redoing it by hand**, then display the history with one line per commit.

### Exercise 6.4 ⭐⭐ — awk (section 6.3)

For each channel, compute the **percentage of orders rated 4 or 5** (column `satisfaction`), with `awk`. Check with pandas.

### Exercise 6.5 ⭐⭐ — Conflict (section 6.1)

A file `params.txt` contains the line `threshold=50`. On a branch `cautious`, you change the value to `threshold=40`; on `main`, your colleague changes it to `threshold=60`. Merge `cautious` into `main`. What happens? Resolve the conflict by keeping the **higher** value, and finish the merge.

### Exercise 6.6 ⭐⭐ — Hidden state (section 6.2)

A notebook contains, from top to bottom, the following five cells: (A) `n = 100`; (B) `rate = 0.19`; (C) `tax = n * rate`; (D) `n = 200`; (E) `print(tax)`. The owner runs them in the order **A, B, D, C, E** (she ran D before C). (a) What does E display? (b) What would E display after "Restart & Run All"? (c) What do you conclude?

### Exercise 6.7 ⭐⭐ — Environment (section 6.3)

Create a virtual environment `env-a`, install `tabulate==0.8.9` in it and record the versions in `requirements.txt`. Then, in a second environment `env-b`, rebuild **exactly the same** libraries from this file alone, and prove that they are identical.

### Exercise 6.8 ⭐⭐ — Shell script (section 6.4)

Write a script `count.sh` that takes **two arguments**, a CSV file and a column number, and displays the number of occurrences of each value in that column (without the header). It must stop with a message and a nonzero error code if it is given the wrong number of arguments or a file that does not exist. Test it on column 1, then on column 4.

### Exercise 6.9 ⭐⭐⭐ — Makefile (section 6.5)

Write a `Makefile` whose target `summary.txt` depends on `orders.csv` and on the script `summary.py`, and which builds it with `python summary.py orders.csv > summary.txt`. Show that: (a) a first `make` builds the target, (b) a second one does nothing, (c) modifying the script (its modification date) triggers the build again, (d) modifying an **unrelated** file (`README.txt`) does not trigger it.

### Exercise 6.10 ⭐⭐⭐ — Synthesis: a reproducible project (section 6.5)

Set up a mini-project "sales report" that brings the whole chapter together: Git repository with `.gitignore`, data, report script, `Makefile`, `sha256` checksum of the data, a commit tagged `v1.0`. Demonstrate its reproducibility: **clone** the repository into another folder, verify the checksum of the data, run `make`, and prove that the report obtained is **identical byte for byte** to the original.

## Solutions

### Solution 6.1

`mkdir -p` creates the nested folders in one go (and the braces create two of them); `find` displays the tree; `tail -n 3` and `wc -l` answer (b) and (c).

```bash
mkdir -p ~/workshop/exercises
cd ~/workshop/exercises
mkdir -p shop-project/{data,src}
cp "$DATA/orders.csv" shop-project/data/
find shop-project | sort
tail -n 3 shop-project/data/orders.csv
wc -l shop-project/data/orders.csv
```
<!--output-->
```text
shop-project
shop-project/data
shop-project/data/orders.csv
shop-project/src
Website,62.6,4,3
Social,37.5,3,4
Website,31.4,4,4
401 shop-project/data/orders.csv
```

The file has 401 lines: 400 orders plus the header.

### Solution 6.2

The score is in the 4th column. We remove the header (`tail -n +2`), extract the column (`cut`), **sort** (essential before `uniq`), then count the groups (`uniq -c`):

```bash
cd ~/workshop/exercises/shop-project/data
tail -n +2 orders.csv | cut -d, -f4 | sort -n | uniq -c
```
<!--output-->
```text
      1 1
     15 2
     85 3
    195 4
    104 5
```

Check with pandas (we expect the same result):

```python
import pandas as pd
df = pd.read_csv("data/orders.csv")
print(df["satisfaction"].value_counts().sort_index())
```
<!--output-->
```text
satisfaction
1      1
2     15
3     85
4    195
5    104
Name: count, dtype: int64
```

Both methods give the same counts: a score of 4 is the most frequent, and very low scores are rare (a single score of 1), which is consistent with an average satisfaction close to 4 (3.96). The total is indeed 400.

### Solution 6.3

`git restore` brings a deleted or modified file back to its state at the last commit. Since our `rm` deleted the file **without** the deletion being recorded, it is the right command:

```bash
cd ~/workshop/exercises
mkdir journal
cd journal
git init -q
echo "Hypothesis: Social orders are smaller." > notes.txt
git add notes.txt
git commit -q -m "First hypothesis"
echo "Test to do: compare the averages by channel." >> notes.txt
git commit -q -am "Add the test to do"
rm notes.txt
ls
git restore notes.txt
cat notes.txt
git log --oneline
```
<!--output-->
```text
Hypothesis: Social orders are smaller.
Test to do: compare the averages by channel.
6de01d2 Add the test to do
82331b4 First hypothesis
```

After the `rm`, `ls` displays nothing (the file is gone); after `git restore`, the file is back with **both its lines**, because they were in the last commit. All this was possible because we had recorded our work: a file that was never committed would have been lost.

### Solution 6.4

For each channel, we count the total number of orders (`n`) and the number of orders rated 4 or 5 (`good`); at the end, we display the percentage. (In `awk`, an array cell that was never used is worth 0, so `good[c]` works even if a channel has no good score.)

```bash
cd ~/workshop/exercises/shop-project/data
awk -F, 'NR > 1 { n[$1]++; if ($4 >= 4) good[$1]++ }
         END { for (c in n) printf "%-10s %.1f%%\n", c, 100 * good[c] / n[c] }' orders.csv | sort
```
<!--output-->
```text
Shop       95.6%
Social     63.0%
Website    69.6%
```

And the check with pandas:

```python
satisfied = (df["satisfaction"] >= 4).groupby(df["channel"]).mean() * 100
print(satisfied.round(1))
```
<!--output-->
```text
channel
Shop       95.6
Social     63.0
Website    69.6
Name: satisfaction, dtype: float64
```

The two approaches agree. The **shop's** customers are the most satisfied: no delivery time, so no penalty (see how the dataset is built in 3.1.2, where the score goes down as the delivery time goes up).

### Solution 6.5

The two branches changed **the same line**: Git cannot choose, so it reports a conflict. We edit the file to keep `threshold=60`, declare the conflict resolved with `git add`, then finish with a commit.

```bash
cd ~/workshop/exercises
mkdir conflict
cd conflict
git init -q
echo "threshold=50" > params.txt
git add params.txt
git commit -q -m "Initial parameter"
git switch -q -c cautious
echo "threshold=40" > params.txt
git commit -q -am "Cautious threshold"
git switch -q main
echo "threshold=60" > params.txt
git commit -q -am "Ambitious threshold"
git merge --no-edit cautious
echo "----- file in conflict -----"
cat params.txt
```
<!--output-->
```text
Auto-merging params.txt
CONFLICT (content): Merge conflict in params.txt
Automatic merge failed; fix conflicts and then commit the result.
----- file in conflict -----
<<<<<<< HEAD
threshold=60
=======
threshold=40
>>>>>>> cautious
```

The file now contains the markers `<<<<<<<`, `=======` and `>>>>>>>` around the two versions. We resolve the conflict by writing the value we want (here we rewrite it directly, which amounts to deleting the markers and the line `threshold=40`):

```bash
echo "threshold=60" > params.txt
git add params.txt
git commit -q --no-edit
git log --oneline --graph
cat params.txt
```
<!--output-->
```text
*   f064400 Merge branch 'cautious'
|\  
| * e4ecc0e Cautious threshold
* | 02f91c5 Ambitious threshold
|/  
* 5ff83b9 Initial parameter
threshold=60
```

The graph clearly shows the **merge** of two lines of work into one commit with two parents. In a real project, do not forget to **run the code again** before you validate.

### Solution 6.6

We simulate the kernel with a dictionary, as in application 6.5. The key point is the **order in which cells are run**, not the order in which they are written:

```python
def play(order):
    memory = {}
    cells = {"A": "n = 100", "B": "rate = 0.19", "C": "tax = n * rate",
             "D": "n = 200", "E": "print(round(tax, 2))"}
    for name in order:
        exec(cells[name], memory)

print("(a) order A, B, D, C, E:", end=" ")
play("ABDCE")
print("(b) Restart & Run All (A, B, C, D, E):", end=" ")
play("ABCDE")
```
<!--output-->
```text
(a) order A, B, D, C, E: 38.0
(b) Restart & Run All (A, B, C, D, E): 19.0
```

(a) In the order actually played, `n` is already 200 when C computes the tax: E displays $200\times0.19=38$. (b) In the order of the file, C is run while `n` is still 100: E displays $100\times0.19=19$. (c) The **same notebook** gives two different results depending on the order of execution: the number the owner saw on screen (38) is not the one that anybody who opens the file and runs everything will get (19). This is exactly the hidden state: **always** restart and run everything before trusting a result. (A careful look at the notebook's logic would also say that cell D, placed *after* C but changing `n`, is probably in the wrong place.)

### Solution 6.7

We create the first environment, install the exact version requested in it, then pin; the second environment is rebuilt solely from `requirements.txt`.

```bash
cd ~/workshop/exercises
mkdir env-demo
cd env-demo
python -m venv env-a
env-a/bin/pip install --quiet "tabulate==0.8.9" 2>&1 | grep -v -i -E "notice|warning"
env-a/bin/pip freeze > requirements.txt
cat requirements.txt
python -m venv env-b
env-b/bin/pip install --quiet -r requirements.txt 2>&1 | grep -v -i -E "notice|warning"
env-b/bin/pip freeze > freeze-b.txt
cmp requirements.txt freeze-b.txt && echo "the two environments are identical"
```
<!--output-->
```text
tabulate==0.8.9
the two environments are identical
```

The `cmp` command compares two files byte by byte and says nothing if they are identical; our `&& echo` then confirms the success. (We call `env-a/bin/pip` directly instead of activating the environment: it is strictly equivalent.)

### Solution 6.8

The script checks its arguments (`$#`) and that the file exists (`-f`), then chains the tools of application 6.6: `tail` (remove the header), `cut` (extract the column), `sort`, `uniq -c`.

```bash
cd ~/workshop/exercises/shop-project
cat > src/count.sh <<'END'
#!/usr/bin/env bash
# count.sh: count of each value in one column of a CSV
# usage: bash src/count.sh file.csv column_number
set -euo pipefail
if [ "$#" -ne 2 ]; then
    echo "usage: $0 file.csv column_number" >&2
    exit 2
fi
if [ ! -f "$1" ]; then
    echo "file not found: $1" >&2
    exit 1
fi
tail -n +2 "$1" | cut -d, -f"$2" | sort | uniq -c
END
echo "--- column 1 (channel) ---"
bash src/count.sh data/orders.csv 1
echo "--- column 4 (satisfaction) ---"
bash src/count.sh data/orders.csv 4
echo "--- errors ---"
bash src/count.sh data/orders.csv; echo "code: $?"
bash src/count.sh missing.csv 1; echo "code: $?"
```
<!--output-->
```text
--- column 1 (channel) ---
    114 Shop
    138 Social
    148 Website
--- column 4 (satisfaction) ---
      1 1
     15 2
     85 3
    195 4
    104 5
--- errors ---
usage: src/count.sh file.csv column_number
code: 2
file not found: missing.csv
code: 1
```

The counts for column 4 are those of exercise 6.2, and those for column 1 match the counts by channel. The two faulty calls display their message and return codes **2** (incorrect usage) and **1** (missing file), as agreed.

### Solution 6.9

The `Makefile` describes how `summary.txt` depends on its two sources. The script `summary.py` is written here in a few lines so that the exercise stands on its own; for the tab, we use the `<TAB>` substitution again.

```bash
cd ~/workshop/exercises
mkdir make-demo
cd make-demo
cp "$DATA/orders.csv" .
cat > summary.py <<'END'
import sys
import pandas as pd

df = pd.read_csv(sys.argv[1])
print(f"{len(df)} rows, {df.shape[1]} columns")
print(df.describe().loc[["mean", "min", "max"]].round(2))
END
echo "Reading notes" > README.txt
cat > Makefile <<'END'
summary.txt: orders.csv summary.py
<TAB>python summary.py orders.csv > summary.txt
END
sed -i 's/^<TAB>/\t/' Makefile
```

```bash
echo "--- (a) first make ---"
make
echo "--- (b) second make ---"
make
echo "--- (c) we touch summary.py ---"
touch summary.py
make
echo "--- (d) we touch README.txt ---"
touch README.txt
make
cat summary.txt
```
<!--output-->
```text
--- (a) first make ---
python summary.py orders.csv > summary.txt
--- (b) second make ---
make: 'summary.txt' is up to date.
--- (c) we touch summary.py ---
python summary.py orders.csv > summary.txt
--- (d) we touch README.txt ---
make: 'summary.txt' is up to date.
400 rows, 4 columns
      amount  delivery_days  satisfaction
mean   60.25           3.29          3.96
min     8.60           0.00          1.00
max   255.70          13.00          5.00
```

(a) The first `make` runs the command; (b) the second answers that the target is already up to date; (c) when the script's date changes, `make` detects that the dependency is more recent than the target and **rebuilds**; (d) `README.txt` is not a dependency: `make` does not react to it. Only what is **declared** as a dependency triggers a rebuild, hence the importance of **listing all** the sources in the rule.

### Solution 6.10

This is the chapter's synthesis project. We build it step by step, then **clone** it to replay it elsewhere. First the project, with its report script (very simple, it writes neither a date nor a random value), its `Makefile` and the checksum of the data:

```bash
cd ~/workshop/exercises
mkdir reproducible-sales
cd reproducible-sales
git init -q
mkdir data src reports
cp "$DATA/orders.csv" data/
sha256sum data/orders.csv > data/CHECKSUMS.sha256
cat > src/report.py <<'END'
import sys
import pandas as pd

df = pd.read_csv(sys.argv[1])
print("# Sales report")
print()
print(f"- Orders: {len(df)}")
print(f"- Average amount: ${df['amount'].mean():.2f}")
print(f"- Average satisfaction: {df['satisfaction'].mean():.2f} / 5")
END
```

We add the `Makefile`, a `.gitignore` and a `README`, then build the report.

```bash
cat > Makefile <<'END'
reports/report.md: data/orders.csv src/report.py
<TAB>python src/report.py data/orders.csv > $@
END
sed -i 's/^<TAB>/\t/' Makefile
printf '.venv/\n__pycache__/\n*.env\n' > .gitignore
printf 'To reproduce everything: sha256sum -c data/CHECKSUMS.sha256 && make\n' > README.md
make
cat reports/report.md
```
<!--output-->
```text
python src/report.py data/orders.csv > reports/report.md
# Sales report

- Orders: 400
- Average amount: $60.25
- Average satisfaction: 3.96 / 5
```

Then we record in Git: the **report produced** is versioned here too so that we can compare it, but in practice you version only the sources (6.1.11). We put on the tag `v1.0`:

```bash
git add .
git commit -q -m "Reproducible report project"
git tag -a v1.0 -m "Delivered version"
git log --oneline
git status --short
```
<!--output-->
```text
2f2edef Reproducible report project
```

Nothing is left "pending" (`git status` is empty). Now for the **proof**: a colleague clones the repository into a brand-new folder, checks the integrity of the data, rebuilds the report (after deleting the cloned one, to be sure that `make` builds it again), and compares:

```bash
cd ~/workshop/exercises
git clone -q reproducible-sales colleague
cd colleague
git checkout -q v1.0
sha256sum -c data/CHECKSUMS.sha256
rm reports/report.md
make
cmp reports/report.md ../reproducible-sales/reports/report.md && echo "identical reports, byte for byte"
```
<!--output-->
```text
data/orders.csv: OK
python src/report.py data/orders.csv > reports/report.md
identical reports, byte for byte
```

The data is intact (`OK`), the report was rebuilt by `make`, and the `cmp` comparison confirms that it is **identical** to the original. This is the operational definition of reproducibility: *a third party, in a fresh folder, gets exactly the same result with one command*. Each element of the chapter played its part: Git (the code and its versions), the `.gitignore`, the `Makefile`, the checksum of the data, and, for the environment, the `requirements.txt` that you would add in a real project.


---

# Volume project and self-assessment — exercises and applications

> 🧭 This workbook chapter closes Volume I: an **end-to-end project** that brings together everything the book has taught, then **thirty questions** to check what you have learned. It uses the database `data/shop.db` (supplied with the book).

## Volume project

> "A data science project is not a model. It is a **question**, some data, an honest answer… and a message that somebody will be able to read."

Six chapters: mathematics, probability, statistics, Python, SQL, tools. You have seen each building block separately, on small examples. This project **puts them together** in a single study from start to finish, the way it happens in a real job: you receive a vague request, you go and get the data, you check them, you explore them, you answer rigorously, and you write a report that a non-specialist can read.

> 🧭 **How to read this project.** It introduces **no new concept**: each step points to the section of the book that explains it. If you get stuck on a step, that is the signal to reread that section, not to start everything over. The best way to use it: read the brief first (P.1), **close the book**, try to answer the owner by your own means, then compare.

### P.1 The brief

Late December 2025. The owner of a shop sends you this message:

> *"Hello! The year is over and my head is spinning a little: orders everywhere, three sales channels, and no idea what really works. Four questions keep running through my mind over the holidays:*
>
> *1. How did my 2025 go? (revenue, rhythm, channels)*
>
> *2. Social media takes up a lot of my time. Do the customers who come from there really spend less than those in the shop, or is it just an impression?*
>
> *3. I suspect that late deliveries lower satisfaction. Is it true, and by how much?*
>
> *4. Who should I get back in touch with in January?*
>
> *I need neither formulas nor jargon: just reliable figures and your advice. Thank you!"*

Turning this message into work takes a **method**. Ours has six steps, which we will follow in order:

| Step | The question we ask ourselves | Tools from the book |
|---|---|---|
| **1. Load and check** | "Are the data reliable?" | SQL (ch. 5), assertions (4.1.10, 4.6) |
| **2. Take a snapshot** | "Broadly, what happened?" | SQL aggregates and windows (5.2, 5.3), figures (4.5) |
| **3. Compare** | "Is this difference real, or due to chance?" | tests, intervals, multiple testing (3.3 to 3.5) |
| **4. Relate** | "Do two variables move together?" | correlation, least squares (1.3, 2.3, 3.1) |
| **5. Segment** | "Which customers should we keep an eye on?" | CTEs (5.3), `NTILE` (workbook, application 5.6) |
| **6. Report** | "What should we say, and with what limits?" | pandas, reproducibility (4.4, ch. 6) |

> 💡 **Intuition.** A good analyst spends **more time on steps 1 and 6** than on the "sophisticated" step. Poorly checked data ruin any analysis; a correct analysis that is poorly explained changes no decision.

### P.2 Step 1: load and check the data

The shop's database was introduced in chapter 5 (section 5.1); it comes with the book in `data/shop.db`. Let us start by opening the connection and looking at what it contains.

```python
import sqlite3
import numpy as np
import pandas as pd

con = sqlite3.connect("data/shop.db")
for table in ["categories", "products", "customers", "orders", "order_lines"]:
    n = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    print(f"{table:16s} {n:4d} rows")
```
<!--output-->
```text
categories          4 rows
products           16 rows
customers          80 rows
orders            400 rows
order_lines       693 rows
```

Before any analysis at all, we **test** the data. These checks are questions whose expected answer we already know: if the answer differs, there is a problem to understand before going any further.

```python
def single_number(sql):
    return con.execute(sql).fetchone()[0]

checks = {
    "no order without a known customer":
        single_number("SELECT COUNT(*) FROM orders o LEFT JOIN customers k USING(customer_id) WHERE k.customer_id IS NULL") == 0,
    "order identifiers are unique":
        single_number("SELECT COUNT(*) - COUNT(DISTINCT order_id) FROM orders") == 0,
    "all dates fall in 2025":
        single_number("SELECT COUNT(*) FROM orders WHERE order_date NOT BETWEEN '2025-01-01' AND '2025-12-31'") == 0,
    "satisfaction always between 1 and 5":
        single_number("SELECT COUNT(*) FROM orders WHERE satisfaction NOT BETWEEN 1 AND 5") == 0,
    "amounts strictly positive":
        single_number("SELECT COUNT(*) FROM orders WHERE amount <= 0") == 0,
    "picked up in the shop = zero delivery time":
        single_number("SELECT COUNT(*) FROM orders WHERE (channel = 'Shop') <> (delivery_days = 0)") == 0,
    "the lines of an order add up to its amount":
        single_number("""SELECT COUNT(*) FROM orders o
                         JOIN (SELECT order_id, ROUND(SUM(quantity * unit_price), 2) AS total
                               FROM order_lines GROUP BY order_id) l USING(order_id)
                         WHERE ABS(o.amount - l.total) > 0.005""") == 0,
}
for name, ok in checks.items():
    print("OK  " if ok else "FAIL", name)
assert all(checks.values()), "at least one check failed: we stop here"
```
<!--output-->
```text
OK   no order without a known customer
OK   order identifiers are unique
OK   all dates fall in 2025
OK   satisfaction always between 1 and 5
OK   amounts strictly positive
OK   picked up in the shop = zero delivery time
OK   the lines of an order add up to its amount
```

> ⚠️ **Why `assert`?** If a check fails, the program **stops** with a message: a noisy crash is better than a report that is elegant and wrong. This is a direct application of the idea in 4.6: an automatic test is worth more than "I had a look, it seemed fine".

The check on shop pickups deserves a word: it verifies a fact that **we** know about the business (nothing is delivered when people come and collect their order). Data are checked with knowledge of the business, not only with technical rules.

One last preparation: loading, in a single query, a pandas table with "one row per order" and the customer's city, which we will work on from here.

```python
df = pd.read_sql_query("""
    SELECT o.order_id, o.customer_id, o.order_date, o.channel, o.amount,
           o.delivery_days, o.satisfaction, k.city
    FROM orders o JOIN customers k USING(customer_id)
    ORDER BY o.order_date, o.order_id
""", con, parse_dates=["order_date"])
df["month"] = df["order_date"].dt.month
print(df.shape)
print(df.dtypes.to_string())
```
<!--output-->
```text
(400, 9)
order_id                  int64
customer_id               int64
order_date       datetime64[us]
channel                     str
amount                  float64
delivery_days             int64
satisfaction              int64
city                        str
month                     int32
```

### P.3 Step 2: a snapshot of the year (question 1)

We start with the basic figures, **computed in SQL** (the database is what aggregates efficiently):

```python
total = pd.read_sql_query("""
    SELECT COUNT(*) AS orders, COUNT(DISTINCT customer_id) AS active_customers,
           ROUND(SUM(amount), 2) AS revenue, ROUND(AVG(amount), 2) AS average_order
    FROM orders""", con)
print(total.to_string(index=False))
```
<!--output-->
```text
 orders  active_customers  revenue  average_order
    400                66  24098.3          60.25
```

Then the rhythm of the year, with the month-to-month change computed by a **window function** (`LAG`, section 5.3):

```python
monthly = pd.read_sql_query("""
    WITH m AS (
        SELECT CAST(strftime('%m', order_date) AS INTEGER) AS month,
               COUNT(*) AS orders, ROUND(SUM(amount), 2) AS revenue
        FROM orders GROUP BY month
    )
    SELECT month, orders, revenue,
           ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month)) / LAG(revenue) OVER (ORDER BY month), 1) AS change_pct
    FROM m ORDER BY month
""", con)
print(monthly.to_string(index=False))
```
<!--output-->
```text
 month  orders  revenue  change_pct
     1      16    996.4         NaN
     2      20   1167.6        17.2
     3      25   1687.1        44.5
     4      36   1843.0         9.2
     5      36   2314.1        25.6
     6      33   2490.7         7.6
     7      42   2570.9         3.2
     8      44   2434.9        -5.3
     9      31   1713.0       -29.6
    10      20   1271.7       -25.8
    11      40   2284.0        79.6
    12      57   3324.9        45.6
```

And the breakdown by channel and by product category (a three-table join: order lines → products → categories):

```python
channels = pd.read_sql_query("""
    SELECT channel, COUNT(*) AS orders, ROUND(SUM(amount), 2) AS revenue,
           ROUND(100.0 * SUM(amount) / (SELECT SUM(amount) FROM orders), 1) AS revenue_share_pct,
           ROUND(AVG(amount), 2) AS average_order
    FROM orders GROUP BY channel ORDER BY revenue DESC""", con)
print(channels.to_string(index=False))
print()
categories = pd.read_sql_query("""
    SELECT g.name AS category, SUM(l.quantity) AS items,
           ROUND(SUM(l.quantity * l.unit_price), 2) AS revenue
    FROM order_lines l
    JOIN products p USING(product_id) JOIN categories g USING(category_id)
    GROUP BY g.name ORDER BY revenue DESC""", con)
print(categories.to_string(index=False))
```
<!--output-->
```text
channel  orders  revenue  revenue_share_pct  average_order
Website     148   8806.5               36.5          59.50
   Shop     114   8528.3               35.4          74.81
 Social     138   6763.5               28.1          49.01

 category  items  revenue
  Jewelry    200  7006.20
 Textiles    184  6994.13
  Pottery    180  6950.23
Cosmetics    196  3147.74
```

> 🛠️ **Application: a single glance.** A twelve-row table is hard to read; a chart is read in two seconds. Here is the monthly revenue **stacked by channel** (left) and, to prepare question 3, the average satisfaction by delivery time (right, with its 95% confidence interval).

```python
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
color = {"Shop": AQUA, "Website": BLUE, "Social": ORANGE}
month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={"width_ratios": [1.25, 1]})

# Left panel: monthly revenue stacked by channel
revenue = df.pivot_table(index="month", columns="channel", values="amount", aggfunc="sum").reindex(range(1, 13)).fillna(0)
base = np.zeros(12)
for channel in ["Shop", "Website", "Social"]:
    ax1.bar(range(1, 13), revenue[channel], bottom=base, color=color[channel], width=0.75, label=channel)
    base += revenue[channel].to_numpy()
ax1.set_xticks(range(1, 13))
ax1.set_xticklabels(month_labels, fontsize=8)
ax1.set_ylabel("revenue ($)")
ax1.set_title("Monthly revenue, by channel")
ax1.legend(frameon=False, ncol=3, loc="upper left", fontsize=8)
ax1.grid(axis="x", visible=False)
```

Then the right panel: the average satisfaction for each bracket of delivery time, with its 95% confidence interval (Student's distribution, section 3.3), and the code that saves the figure.

```python
# Right panel: average satisfaction by delivery time (delivered orders)
delivered = df[df["channel"] != "Shop"]
brackets = [(1, 2), (3, 4), (5, 6), (7, 8), (9, 20)]
labels = ["1-2", "3-4", "5-6", "7-8", "9+"]
means, half_ci = [], []
for a, b in brackets:
    s = delivered.loc[delivered["delivery_days"].between(a, b), "satisfaction"]
    h = stats.t.ppf(0.975, len(s) - 1) * s.std(ddof=1) / np.sqrt(len(s))
    means.append(s.mean()); half_ci.append(h)
ax2.errorbar(range(len(brackets)), means, yerr=half_ci, fmt="o-", color=ORANGE, capsize=4, lw=1.8)
ax2.set_xticks(range(len(brackets)))
ax2.set_xticklabels(labels)
ax2.set_xlabel("delivery time (days)")
ax2.set_ylabel("average satisfaction (1 to 5)")
ax2.set_title("The longer the wait, the lower the rating")
y_top = max(m + h for m, h in zip(means, half_ci)); y_bottom = min(m - h for m, h in zip(means, half_ci))
ax2.set_ylim(y_bottom - 0.15, y_top + 0.15)      # margin so that no error bar is cut off
plt.tight_layout()
plt.savefig("figures/ch07-project-overview.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Left: the shop's monthly revenue in 2025, stacked by channel. Right: average satisfaction of delivered orders by delivery time, with a 95% confidence interval.](figures/ch07-project-overview.png)

**What these figures show for question 1.** (The numbers below are read from the outputs above.)

- Revenue for the year is **\$24,098.30** for 400 orders (average order value **\$60.25**), which readers of chapter 3 will recognize.
- Business is **highly seasonal**: the low point is in January (\$996) and the peak in December (\$3,325), **a factor of 3.3** between the two. May to August forms a high plateau, followed by a drop in September and October, then a rebound as the holidays approach.
- **No channel dominates.** The Shop and Website channels each bring in roughly a third of revenue; the Social channel (social media), with a comparable number of orders (138, against 148 for the website and 114 in the shop), weighs less (28%): its orders are smaller. That is precisely the point of question 2.

A remark on the right-hand chart: the last bracket (9 days and more) has a **very wide** confidence interval, because it contains only a few orders. An isolated point proves nothing; it is the **overall trend** of the five brackets that is convincing. We will put a number on it in step 4.

### P.4 Step 3: do social media customers spend less? (question 2)

Let us rephrase the question so that it can be tested. The owner sees that the orders of customers coming from social media *seem* smaller. What she wants to know is this: **does the difference observed in our 400 orders reflect a real difference between the groups of customers, or could it be due to the luck of the sample?** This is exactly the setting of chapter 3: a test comparing two means (Welch, section 3.4), together with a **confidence interval** (3.3) and a measure of **effect size**, because "significant" does not mean "important" (3.5).

We have **three comparisons** to make (Shop–Social, Shop–Website, Website–Social). According to section 3.5, testing three times increases the risk of a false alarm: we will correct the p-values with **Holm's** method.

```python
from scipy import stats

amounts = {c: g["amount"].to_numpy() for c, g in df.groupby("channel")}
pairs = [("Shop", "Social"), ("Shop", "Website"), ("Website", "Social")]

rows = []
for a, b in pairs:
    x, y = amounts[a], amounts[b]
    res = stats.ttest_ind(x, y, equal_var=False)              # Welch's test
    ci = res.confidence_interval(0.95)                         # 95% CI for the difference in means
    s_pooled = np.sqrt(((len(x) - 1) * x.var(ddof=1) + (len(y) - 1) * y.var(ddof=1)) / (len(x) + len(y) - 2))
    rows.append({"comparison": f"{a} - {b}", "diff_usd": x.mean() - y.mean(),
                 "ci95_low": ci.low, "ci95_high": ci.high, "p_raw": res.pvalue,
                 "cohen_d": (x.mean() - y.mean()) / s_pooled})
tab = pd.DataFrame(rows)
```

Then Holm's correction, written by hand: we sort the p-values, multiply the smallest by 3, the next by 2 and the last by 1, force the sequence to be increasing, and cap it at 1.

```python
# Holm's correction: sort the p-values, multiply the k-th smallest by (m - k + 1),
# force the sequence to be increasing, and cap it at 1.
m = len(tab)
order = tab["p_raw"].argsort().to_numpy()
corrected = np.empty(m)
current = 0.0
for rank, i in enumerate(order):
    current = max(current, min(1.0, (m - rank) * tab.loc[i, "p_raw"]))
    corrected[i] = current
tab["p_holm"] = corrected

with pd.option_context("display.float_format", "{:.4g}".format, "display.width", 140):
    print(tab.to_string(index=False))
```
<!--output-->
```text
      comparison  diff_usd  ci95_low  ci95_high     p_raw  cohen_d    p_holm
   Shop - Social      25.8     16.66      34.94 8.016e-08   0.7222 2.405e-07
  Shop - Website     15.31     5.571      25.04  0.002188   0.3889  0.004377
Website - Social     10.49     2.393      18.59    0.0113   0.2996    0.0113
```

> 📐 **Reading the table.** `diff_usd` is the difference in average order value; `ci95_low` and `ci95_high` bracket the **true** difference with 95% confidence (in the sense of 3.3: the *method* brackets the truth in 95% of cases). **Cohen's d** expresses the difference as a number of standard deviations: about 0.2 is "small", 0.5 "medium", 0.8 "large". Finally, `p_holm` is the p-value **after** correction for multiple comparisons: this is the one to compare with 0.05.

All three differences are significant, even after correction. But p-values do not tell us how much these differences matter: the table shows that they are **of very different sizes**. The gap between Shop and Social is about \$26 per order (a Cohen's d above 0.7: a clearly visible difference), whereas the Website–Social gap is around \$10 (a d of about 0.3, rather small).

The amounts are **skewed** (3.1.3: the mean is pulled up by a few large orders). Let us check that the conclusion does not depend on this choice by comparing the **medians** too, with a **bootstrap** (3.3.5):

```python
rng = np.random.default_rng(42)
B = 5000
x, y = amounts["Shop"], amounts["Social"]
diffs = np.empty(B)
for k in range(B):
    diffs[k] = np.median(rng.choice(x, len(x))) - np.median(rng.choice(y, len(y)))
low, high = np.percentile(diffs, [2.5, 97.5])
print(f"Shop median: ${np.median(x):.2f}   Social median: ${np.median(y):.2f}")
print(f"difference in medians: ${np.median(x) - np.median(y):.2f}   bootstrap 95% CI: [{low:.1f}, {high:.1f}]")
```
<!--output-->
```text
Shop median: $64.85   Social median: $41.50
difference in medians: $23.35   bootstrap 95% CI: [14.6, 31.6]
```

The difference in medians is of the same order as the difference in means, and its interval clearly excludes zero: the conclusion is **robust**.

> ⚠️ **What these tests do not say.** They establish that orders in the Social channel are smaller; they do **not explain why** (cheaper products? younger customers? impulse purchases?). Above all, a smaller order does not mean a less profitable channel: we have neither the costs, nor the time spent, nor the margin. Saying "Social customers spend less per order" is a fact; saying "Social is not worth the effort" would be a conclusion that these data **do not allow** us to draw.

### P.5 Step 4: do delays lower satisfaction? (question 3)

Here we are no longer comparing groups but **relating two variables**: delivery time (in days) and satisfaction (from 1 to 5). One essential detail: the Shop channel has a delivery time of zero by construction (customers leave with their order). If we included it, we would mix two effects: "did the customer have to wait?" and "did the customer come to the shop?". To isolate the effect of the **delivery time**, we restrict ourselves to the **delivered** orders (Website and Social).

```python
delivered = df[df["channel"] != "Shop"].copy()
print(len(delivered), "delivered orders")
print(delivered.groupby("channel")["delivery_days"].agg(["count", "mean", "median", "max"]).round(2))
print()
r_pearson = delivered["delivery_days"].corr(delivered["satisfaction"])
r_spearman = stats.spearmanr(delivered["delivery_days"], delivered["satisfaction"])
print(f"Pearson correlation  : {r_pearson:.3f}")
print(f"Spearman correlation : {r_spearman.statistic:.3f}  (p = {r_spearman.pvalue:.1e})")
```
<!--output-->
```text
286 delivered orders
         count  mean  median  max
channel                          
Social     138  4.49     4.0    9
Website    148  4.70     4.0   13

Pearson correlation  : -0.407
Spearman correlation : -0.365  (p = 1.9e-10)
```

We computed **two** correlations. Pearson measures the *linear* relationship; Spearman works on ranks and does not assume linearity (3.1.7), which suits a rating from 1 to 5 better (an **ordinal** variable, 3.1.1). Both say the same thing: a moderate negative correlation. (In 3.1.7, we found about −0.53 on **all** the orders; the value is weaker here because we removed the Shop channel, whose zero delivery times and high ratings artificially strengthened the link. It is a good example of how a decision about **scope** changes a figure.)

Now let us quantify **the average effect of one extra day**. It is the slope of the least squares line (1.3: we choose the line that minimizes the sum of squared errors; the formula below is the solution):

$$\hat b=\frac{\sum_i (d_i-\bar d)(s_i-\bar s)}{\sum_i (d_i-\bar d)^2}$$

where $d_i$ is the delivery time of order $i$ and $s_i$ its satisfaction rating.

```python
d = delivered["delivery_days"].to_numpy(dtype=float)
s = delivered["satisfaction"].to_numpy(dtype=float)
slope = np.sum((d - d.mean()) * (s - s.mean())) / np.sum((d - d.mean()) ** 2)
intercept = s.mean() - slope * d.mean()
print(f"least squares line: satisfaction = {intercept:.2f} + ({slope:.3f}) x days")

# Bootstrap confidence interval (we resample whole ORDERS)
rng = np.random.default_rng(7)
slopes = np.empty(5000)
for k in range(5000):
    idx = rng.integers(0, len(d), len(d))
    dk, sk = d[idx], s[idx]
    slopes[k] = np.sum((dk - dk.mean()) * (sk - sk.mean())) / np.sum((dk - dk.mean()) ** 2)
slope_low, slope_high = np.percentile(slopes, [2.5, 97.5])
print(f"bootstrap 95% CI for the slope: [{slope_low:.3f}, {slope_high:.3f}]")
```
<!--output-->
```text
least squares line: satisfaction = 4.58 + (-0.180) x days
bootstrap 95% CI for the slope: [-0.228, -0.129]
```

Each additional day of delivery is associated with a drop in satisfaction of about **0.18 points** (on a 5-point scale), and the confidence interval, which does not contain zero, rules out a zero effect. To put it in concrete terms, let us compare **groups of delivery times** (then the same slope, channel by channel, to check that the effect is not a mere artifact of mixing Website and Social):

```python
delivered["group"] = pd.cut(delivered["delivery_days"], bins=[0, 3, 6, 100], labels=["1-3 days", "4-6 days", "7+ days"])
print(delivered.groupby("group", observed=True)["satisfaction"].agg(orders="count", mean="mean").round(2))
print()
for channel, g in delivered.groupby("channel"):
    res = stats.linregress(g["delivery_days"], g["satisfaction"])
    print(f"{channel:10s} slope = {res.slope:.3f} points/day   (r = {res.rvalue:.2f}, {len(g)} orders)")
```
<!--output-->
```text
          orders  mean
group                 
1-3 days      88  4.03
4-6 days     156  3.76
7+ days       42  3.17

Social     slope = -0.182 points/day   (r = -0.38, 138 orders)
Website    slope = -0.181 points/day   (r = -0.44, 148 orders)
```

The three groups are clearly ordered: the longer the delivery time, the lower the average satisfaction, with a gap of **about 0.9 points** between fast deliveries (1 to 3 days) and slow ones (7 days and more). And the slope is about the same in both channels: the phenomenon is not a mixing effect.

One last, natural question from the owner: "*if I brought all my delivery times above 5 days down to 5 days, what would I gain?*" The calculation is easy with the line, and the answer must be worded with **caution**:

```python
slow = delivered[delivered["delivery_days"] > 5]
gain_per_order = (slope * (5 - slow["delivery_days"])).mean()   # slope < 0 and (5 - days) < 0: gain > 0
share = len(slow) / len(delivered)
print(f"{len(slow)} delivered orders out of {len(delivered)} ({100 * share:.0f}%) take more than 5 days")
print(f"expected gain in satisfaction on these orders : +{gain_per_order:.2f} points")
print(f"gain over all deliveries                      : +{share * gain_per_order:.3f} points")
```
<!--output-->
```text
74 delivered orders out of 286 (26%) take more than 5 days
expected gain in satisfaction on these orders : +0.36 points
gain over all deliveries                      : +0.094 points
```

> ⚠️ **Association is not causation.** The slope describes how the two variables **vary together** in our data. It does not prove that shortening delivery times *will* raise the ratings: a hidden factor could act on both at once (perhaps large orders are both slower to prepare and placed by more demanding customers). Here the data are simulated and the relationship was built to be real, but in a real study the honest sentence would be: "*orders delivered more slowly are associated with lower ratings, by about 0.18 points per day*". Telling correlation from causation is one of the great themes of Volume II (chapter 7, optional).

### P.6 Step 5: who to contact in January? (question 4)

This question is not a test: it is **segmentation**. We want a clear list of customers to contact, and a reason to contact them. We build it in SQL with CTEs (5.3) and `NTILE` (workbook, application 5.6). Two criteria:

- **Value**: the customer's total revenue in 2025;
- **Recency**: the number of days since their last order, as of the reference date of December 31, 2025.

First, the principle of **concentration**: what share of revenue comes from the 25% of customers who buy the most? (This is the Pareto principle, often called "80/20".)

```python
concentration = pd.read_sql_query("""
    WITH per_customer AS (
        SELECT customer_id, SUM(amount) AS revenue FROM orders GROUP BY customer_id
    ), classes AS (
        SELECT customer_id, revenue, NTILE(4) OVER (ORDER BY revenue DESC) AS quartile FROM per_customer
    )
    SELECT quartile, COUNT(*) AS customers, ROUND(SUM(revenue), 2) AS revenue,
           ROUND(100.0 * SUM(revenue) / (SELECT SUM(revenue) FROM per_customer), 1) AS revenue_share_pct
    FROM classes GROUP BY quartile ORDER BY quartile
""", con)
print(concentration.to_string(index=False))
```
<!--output-->
```text
 quartile  customers  revenue  revenue_share_pct
        1         17  14063.4               58.4
        2         17   5678.4               23.6
        3         16   3086.4               12.8
        4         16   1270.1                5.3
```

The first quartile (the best customers) accounts for a little more than half of revenue: a **concentrated** customer base. Losing one of these customers costs far more than losing a small one.

Now let us look for the **valuable customers who have gone quiet**: those whose value is in the top two quartiles but who have not ordered anything for more than 90 days.

```python
to_contact = pd.read_sql_query("""
    WITH per_customer AS (
        SELECT k.customer_id, k.first_name, k.last_name, k.city,
               COUNT(o.order_id) AS orders,
               COALESCE(SUM(o.amount), 0) AS revenue,
               MAX(o.order_date) AS last_date
        FROM customers k LEFT JOIN orders o USING(customer_id)
        GROUP BY k.customer_id
    ), classes AS (
        SELECT *, julianday('2025-12-31') - julianday(last_date) AS days_since,
               NTILE(4) OVER (ORDER BY revenue DESC) AS value_quartile
        FROM per_customer WHERE orders > 0
    )
    SELECT first_name || ' ' || last_name AS customer, city, orders, ROUND(revenue, 2) AS revenue_2025,
           last_date AS last_order, CAST(days_since AS INTEGER) AS days_since
    FROM classes
    WHERE days_since > 90 AND value_quartile <= 2
    ORDER BY revenue DESC
""", con)
print(len(to_contact), "valuable customers to contact:")
print(to_contact.to_string(index=False))
never = single_number("SELECT COUNT(*) FROM customers k WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = k.customer_id)")
print(f"\n(in addition, {never} registered customers have never ordered: a different campaign, for a first order)")
```
<!--output-->
```text
5 valuable customers to contact:
   customer   city  orders  revenue_2025 last_order  days_since
 Alex Kelly City E       5         393.0 2025-07-26         158
 Lina Evans City B       4         297.8 2025-08-17         136
 Hugo Kelly City C       6         294.9 2025-09-24          98
Theo Miller City C       6         284.0 2025-08-30         123
 Noah Kelly City G       7         270.3 2025-09-26          96

(in addition, 14 registered customers have never ordered: a different campaign, for a first order)
```

> 💡 **Two lists, two messages.** Customers who **bought a lot and then disappeared** should get a personal message ("it has been a while, here is what's new"). Customers who **signed up but never ordered** call for a first-order offer instead. Mixing them blurs the message.

### P.7 Step 6: write the report

All the work so far is worth something only if it turns into a **clear message**. A report for the owner fits on one page, contains no jargon, gives the key figures, makes recommendations and **states its limits**.

A good practice, inherited from chapter 6 (reproducible research): **never copy a figure by hand** into a report. We generate the text from the results already computed. If the data change tomorrow, the report updates itself.

A small formatting function (comma for thousands, fixed number of decimals), then the values to quote:

```python
month_names = ["January", "February", "March", "April", "May", "June", "July", "August",
               "September", "October", "November", "December"]


def fmt(x, decimals=2):
    """Readable format: 24098.3 -> '24,098.30'."""
    return f"{x:,.{decimals}f}"

total_revenue = total.loc[0, "revenue"]
peak_month = monthly.loc[monthly["revenue"].idxmax()]
low_month = monthly.loc[monthly["revenue"].idxmin()]
t_ss = tab.iloc[0]       # Shop - Social
groups = delivered.groupby("group", observed=True)["satisfaction"].mean()
top_quartile_share = concentration.loc[0, "revenue_share_pct"]
```

Then the text of the report itself: a template in two pieces, in which each number is replaced by the computed value.

```python
report1 = f"""2025 REPORT: THE SHOP
{"=" * 60}

1. The year in brief
   - Revenue: ${fmt(total_revenue)} for {int(total.loc[0, 'orders'])} orders
     (average order value: ${fmt(total.loc[0, 'average_order'])}).
   - A highly seasonal rhythm: low point in {month_names[int(low_month['month']) - 1]} (${fmt(low_month['revenue'], 0)}),
     peak in {month_names[int(peak_month['month']) - 1]} (${fmt(peak_month['revenue'], 0)}).

2. Do social media customers spend less?
   - Yes: an order from social media is ${fmt(t_ss['diff_usd'])} smaller than an order in the shop
     (95% confidence interval: ${fmt(t_ss['ci95_low'])} to ${fmt(t_ss['ci95_high'])}).
   - This gap is not due to chance (corrected p < 0.001) and it is a clear one (Cohen's d = {fmt(t_ss['cohen_d'])}).
   - Caution: we know neither the margins nor the time spent. A smaller order
     does not mean a less profitable channel.

"""
```

Then the rest of the template (delays, customers to contact, limits) and the printing of the full report:

```python
report2 = f"""3. Delays weigh on satisfaction
   - Each extra day of delivery is associated with {fmt(abs(slope), 2)} points less satisfaction
     (95% interval: {fmt(abs(slope_high), 2)} to {fmt(abs(slope_low), 2)}).
   - Delivery in 1 to 3 days: {fmt(groups.iloc[0])} / 5; in 7 days or more: {fmt(groups.iloc[2])} / 5.
   - {len(slow)} deliveries out of {len(delivered)} take more than 5 days: that is where there is something to gain.

4. Customers to contact in January
   - {len(to_contact)} valuable customers have been silent for more than 90 days; the {int(concentration.loc[0, 'customers'])} best customers
     bring in {fmt(top_quartile_share, 1)}% of revenue.
   - {never} registered customers have never ordered: plan a first-order offer.

Limits: a single year of data; no costs; association is not causation.
"""
print(report1 + report2)
```
<!--output-->
```text
2025 REPORT: THE SHOP
============================================================

1. The year in brief
   - Revenue: $24,098.30 for 400 orders
     (average order value: $60.25).
   - A highly seasonal rhythm: low point in January ($996),
     peak in December ($3,325).

2. Do social media customers spend less?
   - Yes: an order from social media is $25.80 smaller than an order in the shop
     (95% confidence interval: $16.66 to $34.94).
   - This gap is not due to chance (corrected p < 0.001) and it is a clear one (Cohen's d = 0.72).
   - Caution: we know neither the margins nor the time spent. A smaller order
     does not mean a less profitable channel.

3. Delays weigh on satisfaction
   - Each extra day of delivery is associated with 0.18 points less satisfaction
     (95% interval: 0.13 to 0.23).
   - Delivery in 1 to 3 days: 4.03 / 5; in 7 days or more: 3.17 / 5.
   - 74 deliveries out of 286 take more than 5 days: that is where there is something to gain.

4. Customers to contact in January
   - 5 valuable customers have been silent for more than 90 days; the 17 best customers
     bring in 58.4% of revenue.
   - 14 registered customers have never ordered: plan a first-order offer.

Limits: a single year of data; no costs; association is not causation.
```

> 🛠️ **Reread this report as if you were the owner.** Is there a word she would not understand ("Cohen's d", "bootstrap")? In the final report, we keep the **figure** and hide the **method**: the technical appendix is the rest of this project, stored in the repository. In the version above, "Cohen's d" is deliberately kept so that you can see where each figure comes from; in the document handed to the owner, we would simply write "a clear difference".

### P.8 Make the project reproducible

A project is finished only when **somebody else can redo it**. Here is the checklist from chapter 6, applied to this project:

| Action | Why | Where to learn it |
|---|---|---|
| A clean folder: `data/`, `sql/`, `analysis/`, `figures/`, `report/` | everything can be found | 6.3 |
| Version control with **Git**, one commit per logical step | you can go back and explain the changes | 6.1 |
| Fix the **seeds** (`default_rng(42)`, `default_rng(7)`) | same results at every run | 3.7, 6.5 |
| List the library versions (`requirements.txt`) | the environment can be recreated | 6.3 |
| Keep the checks from step 1 in the script | doubtful data are caught | 4.6 |
| One **notebook or script** that goes from the raw data to the report | a single action redoes everything | 6.2, 6.5 |

Here is one possible folder structure. It is given as an example (not run): adapt it to your needs.

```text
shop-study-2025/
├── README.md              <- the question, how to rerun, the versions
├── requirements.txt
├── data/
│   └── shop.db
├── sql/                   <- each query in its own file: 01_monthly_revenue.sql, ...
├── analysis/
│   ├── 01_checks.py
│   ├── 02_comparisons.py
│   └── 03_report.py
├── figures/
└── report/
    └── report-2025.md
```

### P.9 What this study does not say, and what comes next

An honest study ends with its **limits**:

- **A single year**: impossible to tell true seasonality from something specific to 2025.
- **No costs**: we have talked about revenue, never about **profit**. The social media channel could be very profitable if selling there costs little.
- **No causation**: the relationships we found are **associations**; to know whether shortening delivery times *would improve* the ratings, we would need an experiment (Volume II, optional chapter 7 on causal inference, and chapter 8 on the design of experiments).
- **Simple variables**: we did not take into account, for example, the delivery city, the type of product or the customers themselves (a very demanding customer always gives low ratings). The models of Volume II (multiple regression, mixed models) make it possible to **account for several factors at once**.

> ✅ **Key takeaways.** What you have just done, from the owner's question to the report, is the **basic cycle of data science**: *ask the question → check the data → describe → compare or relate rigorously → conclude with caution → make it reproducible*. The next volumes will add tools (regression, machine learning, time series…), but this cycle will not change.

## Self-assessment

**How to use it.** Answer **out loud or in writing** before looking at the solution, in one or two sentences. If you do not know, note the section given and go and reread it: this is not a failure, it is the purpose of the exercise. Twenty-five correct answers out of thirty are the sign of a volume well learned.

### Mathematics (chapter 1)

1. What does the equality $A\mathbf v=\lambda\mathbf v$ mean?
2. In which direction should you move to make a function **decrease** as fast as possible?
3. Why is `0.1 + 0.2 == 0.3` equal to `False` in Python, and how do you compare two decimal numbers properly?
4. The owner wants to display 3 products chosen from 8 in a window, regardless of order. How many window displays are possible?

### Probability (chapter 2)

5. A disease affects 1% of the population. A test detects it in 90% of cases, but gives a false positive for 5% of healthy people. You test positive: what is the probability that you are ill?
6. What is the difference between the law of large numbers and the central limit theorem?
7. Order amounts have a standard deviation of \$38. What is the standard deviation of the **mean** of 400 orders?
8. Which distribution for (a) the number of orders received in one hour; (b) whether or not an order is returned?

### Statistics (chapter 3)

9. Why do we divide by $n-1$ and not by $n$ to estimate a variance?
10. What does "95% confidence interval" mean? What does it **not** mean?
11. What is a p-value? Give one common misinterpretation.
12. You run 20 independent tests at the 5% level when **no** effect exists. How many false positives do you expect, and what is the probability of getting **at least one**?
13. When should you prefer the median to the mean?
14. A test gives $p = 10^{-9}$ for a difference of \$0.30 between two average order values. Is this good news?

### Programming (chapter 4)

15. Why is testing whether an element is present so much faster in a `set` or a `dict` than in a large `list`?
16. Why is `df["amount"].sum()` better than a `for` loop over the rows?
17. What does `df.groupby("channel")["amount"].mean()` return: what type, and what index?
18. Give two ways of making a chart misleading.
19. At most how many comparisons does binary search make on a sorted list of one million elements?
20. What is a unit test for, and why is it worth more than "I had a look, it seemed fine"?

### SQL (chapter 5)

21. What is the difference between a primary key and a foreign key?
22. What is the difference between `WHERE` and `HAVING`?
23. You want the list of **all** customers with their number of orders, including those who have never ordered. Which join?
24. Why does `WHERE phone = NULL` never return anything, and what should you write instead?
25. How does a window function (`OVER`) differ from a `GROUP BY`?
26. Why normalize a database (up to 3NF)?

### Tools (chapter 6)

27. What is the difference between `git add` and `git commit`?
28. Why can a notebook give different results depending on who runs it, and how do you guard against that?
29. What is a `requirements.txt` file for?
30. Which command quickly counts the lines of a CSV file, and why must you subtract one?

### Checking the numerical answers

For the numerical questions, rather than trusting our memory, **let us compute**. The code below checks the answers to questions 3, 4, 5, 7, 12 and 19.

```python
import math

# Q3: floating-point arithmetic
print("Q3  0.1 + 0.2 == 0.3:", 0.1 + 0.2 == 0.3, "| with a tolerance:", math.isclose(0.1 + 0.2, 0.3))

# Q4: combinations
print("Q4  C(8,3) =", math.comb(8, 3))

# Q5: Bayes' formula
prevalence, sensitivity, false_positives = 0.01, 0.90, 0.05
p_positive = sensitivity * prevalence + false_positives * (1 - prevalence)
print(f"Q5  P(ill | positive test) = {sensitivity * prevalence / p_positive:.4f}")

# Q7: standard deviation of a mean
print(f"Q7  38 / sqrt(400) = ${38 / math.sqrt(400):.2f}")

# Q12: multiple testing
print(f"Q12 expected false positives: {20 * 0.05:.0f}; P(at least one) = {1 - 0.95 ** 20:.4f}")

# Q19: binary search
print("Q19 max comparisons for 1,000,000 elements:", math.ceil(math.log2(1_000_000 + 1)))
```
<!--output-->
```text
Q3  0.1 + 0.2 == 0.3: False | with a tolerance: True
Q4  C(8,3) = 56
Q5  P(ill | positive test) = 0.1538
Q7  38 / sqrt(400) = $1.90
Q12 expected false positives: 1; P(at least one) = 0.6415
Q19 max comparisons for 1,000,000 elements: 20
```

## Solutions to the questions

**1.** $\mathbf v$ is an **eigenvector** of $A$: the matrix does not change its direction, it stretches (or shrinks) it by a factor $\lambda$, the **eigenvalue**. (1.1.3)

**2.** In the direction **opposite to the gradient**, which points toward the steepest ascent. This is the principle of gradient descent. (1.2 and 1.3)

**3.** Decimal numbers are stored in binary, and $0.1$ has no finite binary representation: only an **approximation** is stored. We compare with a tolerance (`math.isclose`, `np.isclose`), never with `==`. (1.5)

**4.** $\binom{8}{3}=\dfrac{8!}{3!\,5!}=56$ window displays. Since order does not matter, we divide the $8\times7\times6=336$ arrangements by the $3!=6$ ways of ordering them. (1.6)

**5.** About **15.4%**, far from the 90% most people guess. Out of 1,000 people, 10 are ill (9 detected) and 990 are healthy (about 49.5 false positives): only $9$ positives out of about $58.5$ are really ill. That is what happens when the disease is rare. (2.1)

**6.** The law of large numbers says that the **sample mean converges** to the expected value as $n$ grows; the central limit theorem describes **how it fluctuates** around it: approximately according to a normal distribution with standard deviation $\sigma/\sqrt n$, whatever the original distribution. (2.4)

**7.** $38/\sqrt{400}=38/20=1.9$, that is \$1.90: the mean is much more stable than each individual order. That is the reason we average. (2.4)

**8.** (a) A **Poisson** distribution (rare, independent events in an interval of time); (b) a **Bernoulli** distribution (two outcomes), or binomial if we count the number of returns out of $n$ orders. (2.2)

**9.** Because we measure deviations from the mean **of the sample**, which is itself fitted to the data: the deviations are slightly too small. Dividing by $n-1$ corrects this bias and makes the estimator **unbiased**. (3.2)

**10.** The **method** produces an interval that contains the true value in 95% of possible samples. It does **not** mean "a 95% chance that the true value is in this particular interval": once computed, the interval either contains the true value or does not. (3.3.2)

**11.** The probability of observing a result **at least as extreme** as ours, *if the null hypothesis were true*. Common misinterpretation: "it is the probability that the null hypothesis is true". (3.5.1 and 3.5.2)

**12.** We expect $20\times0.05=1$ false positive, and the probability of at least one is $1-0.95^{20}\approx64\%$: hence the need to correct for multiple testing. (3.5.5)

**13.** When the distribution is **skewed** or contains **extreme values** (amounts, incomes, durations): the median is robust, while the mean is pulled by the tail. (3.1.3)

**14.** Not really: with enough data, even a tiny difference becomes "significant". \$0.30 on a \$60 order has **no practical importance**. Always look at the **effect size** and the confidence interval, not only at the p-value. (3.5.3)

**15.** A `set` or a `dict` uses a **hash table**: it computes directly where the element is (almost constant cost). A list has to be **scanned** element by element (cost proportional to its size). (4.3.2 and 4.8)

**16.** The vectorized sum runs in **compiled code** on a contiguous array, without the overhead of the Python interpreter on every row: it is usually much faster (at least several times, often far more depending on the size of the array), and shorter to write. (4.4 and 4.8)

**17.** A pandas **Series** whose index is the channel (Shop, Social, Website) and whose values are the average amounts. (4.4)

**18.** For example: **truncating the vertical axis** (a real gap of 2% can look like a ratio of 5 to 1), using a **3D pie chart** (perspective distorts the areas) or a **double vertical axis** (any correlation can be made "visible" by choosing the scales). A bar must always start from zero. (4.5.6)

**19.** **20** comparisons at most ($2^{20}=1{,}048{,}576>10^6$): each comparison halves the search interval. Searching an unsorted list would take up to a million. (4.3.5)

**20.** A unit test **checks automatically** that a function returns the expected result on known cases. Rerun at every change, it catches a regression immediately; a quick look forgets the edge cases and cannot be replayed. (4.6)

**21.** The **primary key** uniquely identifies each row of a table. A **foreign key** is a column that references the primary key of another table: it is what creates the link between the tables. (5.1)

**22.** `WHERE` filters the **rows** before grouping; `HAVING` filters the **groups** after aggregation (for example "customers with more than 5 orders"). (5.2.4)

**23.** A **`LEFT JOIN`** from `customers` to `orders`: it keeps all the customers, with `NULL` (or 0 after a `COUNT` on the right-hand column) for those who have no order. An `INNER JOIN` would make them disappear. (5.2.5)

**24.** Because `NULL` means "unknown": comparing anything with `NULL` gives "unknown", never "true". You must write `WHERE phone IS NULL`. (5.2.7)

**25.** `GROUP BY` **reduces** several rows to a single one per group; a window function **keeps all the rows** and adds a column computed over a "window" of neighboring rows (ranking, running total, previous row). (5.3.1)

**26.** To **avoid redundancy** (the same information written in several places) and therefore update, insertion and deletion **anomalies**: each fact is stored **only once**. (5.4)

**27.** `git add` **prepares** the changes (staging area); `git commit` **records** what has been prepared in the history, with a message. This lets you put together coherent commits. (6.1.3)

**28.** Because cells can be run **out of order**, and the kernel keeps in memory variables that no longer exist in the file: this is the **hidden state**. Protection: *Restart & Run All* before sharing the notebook or taking a result from it. (6.2.3)

**29.** It **lists the libraries and their versions** that are needed, so that anyone can recreate the same environment (`pip install -r requirements.txt`). (6.3.6)

**30.** `wc -l file.csv`. You must subtract **1**: the first line is the header (the column names), not an observation. (6.3)

### Your self-assessment grid

For each line, tick mentally: **I can explain it** / **I can do it** / **to review**. The sections to reread are given.

| Skill | Where to work on it again |
|---|---|
| Handle vectors and matrices, interpret eigenvalues and the SVD | 1.1 |
| Differentiate, compute a gradient, run a gradient descent | 1.2, 1.3 |
| Compute with conditional probabilities and apply Bayes | 2.1 |
| Choose a distribution and compute its expected value and variance | 2.2, 2.3 |
| Explain the law of large numbers and the central limit theorem | 2.4 |
| Describe a dataset (center, spread, shape) and plot it | 3.1 |
| Estimate a parameter, build and interpret a confidence interval | 3.2, 3.3 |
| Carry out a test, read a p-value, correct for multiple testing | 3.4, 3.5 |
| Write a Python program with functions, loops, dictionaries | 4.1, 4.3 |
| Handle a table with pandas (filter, group, join) | 4.4 |
| Produce an honest, readable chart | 4.5 |
| Write SQL queries with joins and aggregations | 5.2 |
| Use window functions and CTEs | 5.3 |
| Design a normalized schema | 5.1, 5.4 |
| Version a project with Git | 6.1 |
| Use notebooks, the command line and virtual environments | 6.2, 6.3 |
| Carry out a small project from start to finish | Volume project |
