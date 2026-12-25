## 1.3 Optimization: finding the best choice

Almost every data science problem comes down to the same question: **among all the possible values of my model's parameters, which one is best?** And "best" means the one that **minimizes an error** (or maximizes a gain). This is the third sentence of our epigraph: *learning is minimizing an error*. Everything we have seen in this chapter (vectors, matrices, derivatives, gradients) comes together here.

### 1.3.1 The optimization problem

An **optimization problem** consists of finding the parameters $\boldsymbol{\theta}$ that minimize an **objective function** $f(\boldsymbol{\theta})$ (also called a *cost function* or *loss function*):

$$\boldsymbol{\theta}^\star = \underset{\boldsymbol{\theta}}{\arg\min}\; f(\boldsymbol{\theta}).$$

The notation $\arg\min$ reads "the argument that minimizes": we want to know **where** the minimum is reached, not just its value. Maximizing $f$ is the same as minimizing $-f$, so we can always turn the problem into a minimization.

We have already met two problems of this kind:

- the profit $P(q)$ from section 1.2 (one variable, maximization);
- the loss $L(a, b)$ of a line fitted to points (two variables, minimization).

> 💡 **A useful reminder.** At points where the gradient vanishes ($\nabla f = \mathbf{0}$), the function is "flat". These points are **candidates**: a local minimum, a local maximum, or a saddle point. The question is which one, and above all whether it is the **best of all** (a *global* minimum) or only the best in its neighborhood (a *local* minimum).

### 1.3.2 Convexity: when there is only one valley

> 💡 **Intuition.** Picture a bowl: wherever you place a marble, it rolls to the single lowest point. Now picture a mountain landscape with several valleys: the marble can get stuck in a small valley while a deeper one exists elsewhere. A **convex** function is a bowl: **no way to get trapped**.

Formally, $f$ is **convex** if, for any two points $\mathbf{x}$ and $\mathbf{y}$ and every $t \in [0, 1]$,

$$f\bigl(t\,\mathbf{x} + (1-t)\,\mathbf{y}\bigr) \;\le\; t\,f(\mathbf{x}) + (1-t)\,f(\mathbf{y}).$$

Graphically: **the chord joining two points of the curve never goes below the curve**. For a twice-differentiable function of one variable, this is equivalent to $f''(x) \ge 0$ everywhere.

| Function | $f''$ | Convex? |
|---|---|---|
| $x^2$ | $2$ | yes |
| $\lvert x\rvert$ | (not differentiable at 0, but the chord stays above) | yes |
| $e^x$ | $e^x > 0$ | yes |
| $x^3$ | $6x$ (changes sign) | **no** |
| $\sin x$ | $-\sin x$ (changes sign) | **no** |

The property that makes convexity so valuable:

> **Theorem.** If $f$ is convex, **every local minimum is a global minimum**.

> 📐 **Proof.** We argue by contradiction. Let $\mathbf{x}^\star$ be a local minimum of $f$, and suppose there is a point $\mathbf{y}$ with $f(\mathbf{y}) < f(\mathbf{x}^\star)$. For $t \in (0, 1)$, consider the point $\mathbf{z}_t = (1-t)\,\mathbf{x}^\star + t\,\mathbf{y}$, on the segment joining $\mathbf{x}^\star$ to $\mathbf{y}$. By convexity,
>
> $$f(\mathbf{z}_t) \le (1-t)\,f(\mathbf{x}^\star) + t\,f(\mathbf{y}) < (1-t)\,f(\mathbf{x}^\star) + t\,f(\mathbf{x}^\star) = f(\mathbf{x}^\star).$$
>
> But as $t \to 0$, the point $\mathbf{z}_t$ gets closer to $\mathbf{x}^\star$ while keeping $f(\mathbf{z}_t) < f(\mathbf{x}^\star)$: so there are points arbitrarily close to $\mathbf{x}^\star$ where $f$ is smaller. This contradicts the fact that $\mathbf{x}^\star$ is a local minimum. $\blacksquare$

#### The least-squares loss is convex

Here is the result that explains why linear regression is "easy" to optimize. For a linear model, the loss is written with a data matrix $\mathbf{X}$ (one row per individual), a parameter vector $\boldsymbol{\theta}$ and a target vector $\mathbf{y}$:

$$L(\boldsymbol{\theta}) = \|\mathbf{y} - \mathbf{X}\boldsymbol{\theta}\|^2.$$

Its gradient is $\nabla L(\boldsymbol{\theta}) = -2\,\mathbf{X}^\top(\mathbf{y} - \mathbf{X}\boldsymbol{\theta})$ (the matrix form of what we computed by hand in 1.2.2), and its second derivative, the **Hessian matrix**, is $\mathbf{H} = 2\,\mathbf{X}^\top\mathbf{X}$.

> 📐 **Proof: the Hessian is positive semidefinite, so $L$ is convex.** For any vector $\mathbf{v}$,
>
> $$\mathbf{v}^\top\mathbf{H}\,\mathbf{v} = 2\,\mathbf{v}^\top\mathbf{X}^\top\mathbf{X}\,\mathbf{v} = 2\,\|\mathbf{X}\mathbf{v}\|^2 \;\ge\; 0.$$
>
> A Hessian whose eigenvalues are all nonnegative corresponds to a convex function (the counterpart in several variables of $f'' \ge 0$). $\blacksquare$
>
> Moreover, if the columns of $\mathbf{X}$ are **independent** (full rank), then $\mathbf{X}\mathbf{v} = \mathbf{0}$ is possible only for $\mathbf{v} = \mathbf{0}$: the Hessian is positive definite, and the bowl has a **unique** bottom.

Here we meet the rank from section 1.1 again. Take our redundant columns (price before tax and price with tax): if $\mathbf{X}$ contains both, then $\boldsymbol{\theta} = (1, 0)$ ("use the price before tax") and $\boldsymbol{\theta} = (0, 1/1.19)$ ("use the price with tax divided by 1.19") produce **exactly the same predictions** and therefore the same loss: the bottom of the bowl is a *trough*, not a point. The minimum exists but is not unique.

```python hide
import numpy as np

before_tax = np.array([40.0, 25.0, 60.0, 15.0])
X_redundant = np.column_stack([before_tax, 1.19 * before_tax])
for theta in [(1.0, 0.0), (0.0, 1 / 1.19)]:
    print("theta =", np.round(theta, 4), "-> predictions:", np.round(X_redundant @ np.array(theta), 4))
```
<!--output-->
```text
theta = [1. 0.] -> predictions: [40. 25. 60. 15.]
theta = [0.     0.8403] -> predictions: [40. 25. 60. 15.]
```

For our little three-point example, the Hessian is $2\mathbf{X}^\top\mathbf{X}$, where $\mathbf{X}$ is made of the column $x = (1,2,3)$ and a column of 1s. We compute $\mathbf{X}^\top\mathbf{X} = \begin{pmatrix}14 & 6\\ 6 & 3\end{pmatrix}$, so

$$\mathbf{H} = \begin{pmatrix}28 & 12\\ 12 & 6\end{pmatrix}, \qquad \operatorname{tr}\mathbf{H} = 34,\quad \det\mathbf{H} = 168 - 144 = 24,$$

which means its eigenvalues are $\lambda = 17 \pm \sqrt{265}$, about $33.28$ and $0.72$.

```python hide
x = np.array([1.0, 2.0, 3.0])
y = np.array([2.0, 3.0, 5.0])
X = np.column_stack([x, np.ones_like(x)])          # columns: x and 1  ->  theta = (a, b)

H = 2 * X.T @ X
print("Hessian:\n", H)
print("eigenvalues:", np.linalg.eigvalsh(H).round(3))
```
<!--output-->
```text
Hessian:
 [[28. 12.]
 [12.  6.]]
eigenvalues: [ 0.721 33.279]
```

Both eigenvalues ($0.72$ and $33.28$) are positive: $L$ is convex, with a unique minimum. Notice, however, that they are **very unequal** (a ratio of 46). This means the bowl is very elongated: steep in one direction, almost flat in the other. We are about to see that this has concrete consequences.

### 1.3.3 Gradient descent

> 💡 **Intuition.** You are a hiker in the fog; you cannot see the valley, but you can feel the slope under your feet. The strategy: **take a step in the direction where the ground drops the most, then repeat**. We already know that this direction is $-\nabla f$.

#### The algorithm

Start from an initial point $\boldsymbol{\theta}_0$ and repeat:

$$\boxed{\;\boldsymbol{\theta}_{k+1} = \boldsymbol{\theta}_k - \eta\,\nabla f(\boldsymbol{\theta}_k)\;}$$

The number $\eta > 0$ is the **learning rate**: the length of our strides. We stop when the gradient is almost zero, or after a fixed number of iterations.

#### A one-variable example, worked by hand

Let us minimize $f(x) = (x - 3)^2$. Its derivative is $f'(x) = 2(x - 3)$ and its minimum is obviously at $x = 3$. Start from $x_0 = 0$ with $\eta = 0.1$.

> 🧪 **Step by step.**
>
> - $x_1 = 0 - 0.1 \times 2(0 - 3) = 0 + 0.6 = 0.6$
> - $x_2 = 0.6 - 0.1 \times 2(0.6 - 3) = 0.6 + 0.48 = 1.08$
> - $x_3 = 1.08 - 0.1 \times 2(1.08 - 3) = 1.08 + 0.384 = 1.464$
>
> We move toward 3 in shorter and shorter steps (the slope gets gentler as we near the bottom).

Can we predict this behavior? Yes, and it is instructive:

> 📐 **Proof: when does the descent converge?** Write the iteration: $x_{k+1} = x_k - 2\eta(x_k - 3)$. Subtract 3 from both sides:
>
> $$x_{k+1} - 3 = (x_k - 3) - 2\eta(x_k - 3) = (1 - 2\eta)\,(x_k - 3).$$
>
> So the gap to the minimum is **multiplied at each step by the same factor** $(1 - 2\eta)$. By induction, $x_k - 3 = (1 - 2\eta)^k\,(x_0 - 3)$. This gap tends to zero if and only if $|1 - 2\eta| < 1$, that is,
>
> $$0 < \eta < 1.$$
>
> With $\eta = 0.1$ the factor is $0.8$: the error shrinks by 20% at each step ($x_1 - 3 = 0.8 \times (-3) = -2.4$, so $x_1 = 0.6$ ✔). The case $\eta = 0.5$ gives a factor of 0: convergence **in a single step** (this is the ideal learning rate, equal to the inverse of the curvature $f'' = 2$). For $\eta > 1$ the factor exceeds 1 in absolute value: the error **grows** at each step. $\blacksquare$

Here are the first six steps for five values of $\eta$ (starting at $x_0 = 0$):

| $\eta$ | $x_0$ | $x_1$ | $x_2$ | $x_3$ | $x_4$ | $x_5$ | $x_6$ |
|---|---|---|---|---|---|---|---|
| 0.1 | 0 | 0.6 | 1.08 | 1.464 | 1.771 | 2.017 | 2.214 |
| 0.5 | 0 | 3 | 3 | 3 | 3 | 3 | 3 |
| 0.9 | 0 | 5.4 | 1.08 | 4.536 | 1.771 | 3.983 | 2.214 |
| 1.0 | 0 | 6 | 0 | 6 | 0 | 6 | 0 |
| 1.1 | 0 | 6.6 | −1.32 | 8.184 | −3.221 | 10.465 | −5.958 |


```python hide
grad_1d = lambda x: 2 * (x - 3)

for eta in [0.1, 0.5, 0.9, 1.0, 1.1]:
    x_k = 0.0
    sequence = [x_k]
    for _ in range(6):
        x_k = x_k - eta * grad_1d(x_k)
        sequence.append(round(x_k, 3))
    print(f"eta = {eta:<4}", sequence)
```
<!--output-->
```text
eta = 0.1  [0.0, 0.6, 1.08, 1.464, 1.771, 2.017, 2.214]
eta = 0.5  [0.0, 3.0, 3.0, 3.0, 3.0, 3.0, 3.0]
eta = 0.9  [0.0, 5.4, 1.08, 4.536, 1.771, 3.983, 2.214]
eta = 1.0  [0.0, 6.0, 0.0, 6.0, 0.0, 6.0, 0.0]
eta = 1.1  [0.0, 6.6, -1.32, 8.184, -3.221, 10.465, -5.958]
```

We see that $\eta = 0.1$ converges gently; $\eta = 0.5$ lands on 3 at the very first step; $\eta = 0.9$ converges **while oscillating** from one side of the minimum to the other; $\eta = 1$ oscillates forever between 0 and 6 without ever converging; $\eta = 1.1$ **diverges** (the values move further and further away).

![Gradient descent on f(x) = (x−3)² for three learning rates: cautious (slow), well chosen (fast), too large (divergence).](figures/ch01-descent-1d.png)

> ⚠️ **Pitfall: choosing the learning rate.** Too small, and the computation is slow; too large, and the algorithm diverges. In practice, the learning rate is tuned by trial and error, or with adaptive methods (which we will see in volume III).

#### Gradient descent in two dimensions: fitting a line

Now for the line fitted to the points $(1,2)$, $(2,3)$, $(3,5)$. For the loss $L(\boldsymbol{\theta}) = \|\mathbf{y} - \mathbf{X}\boldsymbol{\theta}\|^2$, the gradient is $-2\mathbf{X}^\top(\mathbf{y} - \mathbf{X}\boldsymbol{\theta})$. The whole algorithm fits in five lines:

1. choose a starting point $\boldsymbol{\theta}_0$ and a learning rate $\eta$;
2. compute the gradient $\mathbf{g} = \nabla L(\boldsymbol{\theta})$;
3. if $\|\mathbf{g}\|$ is almost zero, stop;
4. otherwise, replace $\boldsymbol{\theta}$ with $\boldsymbol{\theta} - \eta\,\mathbf{g}$;
5. go back to 2 (at most a fixed number of times).

The full code is in application 1.8 of the workbook.

```python hide
def gradient_descent(grad, theta0, eta, n_iter=1000, tol=1e-8):
    """Gradient descent: returns the final point and the path taken."""
    theta = np.array(theta0, dtype=float)
    path = [theta.copy()]
    for _ in range(n_iter):
        g = grad(theta)
        if np.linalg.norm(g) < tol:          # almost flat: stop
            break
        theta = theta - eta * g
        path.append(theta.copy())
    return theta, np.array(path)

def grad_L(theta, X, y):
    return -2 * X.T @ (y - X @ theta)

def loss_L(theta, X, y):
    return np.sum((y - X @ theta)**2)
```

We saw that the eigenvalues of the Hessian are 0.72 and 33.28. For the descent to converge, the learning rate must be less than $2/\lambda_{\max} = 2/33.28 \approx 0.060$ (the same reasoning as $0 < \eta < 1$ in one dimension, where the curvature was 2). Let us try a learning rate of $0.05$ (acceptable), then $0.07$ (too large). Here is what we observe.

```python hide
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

With $\eta = 0.05$, the algorithm converges to $(1.5,\;0.3333)$, the line $y = 1.5x + 1/3$, but it needs **335 iterations** for a three-point problem. With $\eta = 0.07$ (just above the 0.060 limit), the loss **explodes**.

Why so many iterations? Because of the elongated bowl: the learning rate is limited by the steep direction (eigenvalue 33), but progress in the almost flat direction (eigenvalue 0.72) is tiny. There is a classic and very simple cure: **center** the variable. Instead of $x = (1, 2, 3)$, use $x - \bar{x} = (-1, 0, 1)$.

> 🧪 **Why does this help?** With the centered column, the product $\mathbf{X}^\top\mathbf{X}$ becomes **diagonal**: $\begin{pmatrix}2&0\\0&3\end{pmatrix}$. The two directions become independent, with comparable curvatures (4 and 6 for the Hessian). The bowl is almost round.

```python hide
xc = x - x.mean()
Xc = np.column_stack([xc, np.ones_like(xc)])
print("eigenvalues (centered variable):", np.linalg.eigvalsh(2 * Xc.T @ Xc).round(3))

theta_c, path_c = gradient_descent(lambda t: grad_L(t, Xc, y), [0, 0], eta=0.15, n_iter=5000, tol=1e-6)
a, b_centered = theta_c
print("centered variable: iterations =", len(path_c) - 1, "   (a, b') =", theta_c.round(4))
print("back to the original line: a =", round(a, 4), "  b =", round(b_centered - a * x.mean(), 4))
```
<!--output-->
```text
eigenvalues (centered variable): [4. 6.]
centered variable: iterations = 18    (a, b') = [1.5    3.3333]
back to the original line: a = 1.5   b = 0.3333
```

**18 iterations instead of 335**, for exactly the same result. (The original line is recovered with $b = b' - a\,\bar{x}$.) This is why variables are almost always **centered and standardized** before training a model by gradient descent.

Finally, for this particular problem there is an **exact** solution, with no iterating. The gradient vanishes when $-2\mathbf{X}^\top(\mathbf{y} - \mathbf{X}\boldsymbol{\theta}) = \mathbf{0}$, that is, when

$$\mathbf{X}^\top\mathbf{X}\,\boldsymbol{\theta} = \mathbf{X}^\top\mathbf{y},$$

a linear system (the "normal equations") that we know how to solve from 1.1.2. Here $\mathbf{X}^\top\mathbf{X} = \begin{pmatrix}14&6\\6&3\end{pmatrix}$ (with determinant $6$) and $\mathbf{X}^\top\mathbf{y} = (23,\,10)^\top$, so

$$\boldsymbol{\theta} = \frac16\begin{pmatrix}3&-6\\-6&14\end{pmatrix}\begin{pmatrix}23\\10\end{pmatrix} = \frac16\begin{pmatrix}9\\2\end{pmatrix} = \begin{pmatrix}1.5\\ 1/3\end{pmatrix},$$

the same line $y = 1.5\,x + 1/3$ as gradient descent, found without iterating.

```python hide
theta_exact = np.linalg.solve(X.T @ X, X.T @ y)
print("normal equations:", theta_exact.round(4))
```
<!--output-->
```text
normal equations: [1.5    0.3333]
```

So why use gradient descent at all? Because **most models have no exact solution**: neural networks, logistic regression, and so on. Gradient descent works wherever we can compute a gradient. Linear regression is our training ground, because we know the right answer.

![Path of gradient descent over the contour lines of the loss, with the raw variable (left) and the centered variable (right). The elongated bowl forces a zigzag; the almost round bowl lets us go straight to the goal.](figures/ch01-descent-2d.png)

> 📒 **Practice.** Workbook, chapter 1: application 1.8, exercises 1.6 and 1.8.

### 1.3.4 A decision example: the price that maximizes revenue

Here is a small, realistic decision problem that brings the whole chapter together. Application 1.9 of the workbook goes through it again step by step with code. The owner has tested eight prices for the same ceramic bowl, each for one week:

| Price $p$ (dollars) | 25 | 28 | 31 | 34 | 37 | 40 | 43 | 46 |
|-------------------|---|---|---|---|---|---|---|---|
| Sales $q$ (pieces) | 93 | 82 | 82 | 69 | 67 | 56 | 56 | 47 |

**Step 1: model the demand.** We assume a linear relationship $q = \alpha + \beta\,p$ and look for $\alpha$ and $\beta$ by gradient descent. Here prices are around 35 and sales around 70: the variables are not on the same scale. So we apply what we have just learned: **standardize the price** before descending.

```python hide
price = np.array([25, 28, 31, 34, 37, 40, 43, 46], dtype=float)
sales = np.array([93, 82, 82, 69, 67, 56, 56, 47], dtype=float)

z = (price - price.mean()) / price.std()                 # standardized price
Z = np.column_stack([z, np.ones_like(z)])

theta, path = gradient_descent(lambda t: grad_L(t, Z, sales), [0, 0], eta=0.05, n_iter=1000, tol=1e-6)
print("iterations:", len(path) - 1)

# back to the original units: q = alpha + beta * p
beta = theta[0] / price.std()
alpha = theta[1] - theta[0] * price.mean() / price.std()
print(f"alpha = {alpha:.3f}   beta = {beta:.3f}")
print("check with np.polyfit:", np.polyfit(price, sales, 1).round(3)[::-1])
```
<!--output-->
```text
iterations: 13
alpha = 143.944   beta = -2.111
check with np.polyfit: [143.944  -2.111]
```

Only thirteen iterations. The fitted model is $q \approx 143.9 - 2.11\,p$: **each dollar added to the price loses about 2.1 sales per week**. (A direct fit with the normal equations gives exactly the same values.)

**Step 2: write the revenue.** Revenue is price times quantity sold:

$$R(p) = p \cdot q(p) = p\,(\alpha + \beta\,p) = \alpha\,p + \beta\,p^2.$$

**Step 3: maximize.** Differentiate and set to zero: $R'(p) = \alpha + 2\beta\,p = 0$, hence

$$p^\star = -\frac{\alpha}{2\beta}.$$

Since $\beta < 0$, we have $R'' = 2\beta < 0$: it is indeed a maximum.

```python hide
p_opt = -alpha / (2 * beta)
R = lambda p: p * (alpha + beta * p)
print(f"optimal price p* = ${p_opt:.2f}")
print(f"expected revenue at p*  : ${R(p_opt):,.1f} per week")
print(f"expected revenue at $40 : ${R(40):,.1f} per week")
print(f"expected revenue at $46 : ${R(46):,.1f} per week")
```
<!--output-->
```text
optimal price p* = $34.09
expected revenue at p*  : $2,453.7 per week
expected revenue at $40 : $2,380.0 per week
expected revenue at $46 : $2,154.3 per week
```

![Left: the eight measurements and the fitted demand line. Right: expected revenue by price, with its maximum near 34 dollars.](figures/ch01-demand-revenue.png)

**Result.** The price that maximizes revenue is about **\$34**, with an expected weekly revenue of \$2,454. At the current price of \$40, it would be \$2,380: lowering the price by 6 dollars would bring in a little over **\$70 more per week**, about 3% better.

> ⚠️ **Caution.** This result comes from **eight** points and a very simple model. It says nothing about uncertainty (how far off could $p^\star$ be?), about profit (here we maximized *revenue*, ignoring costs), or about extrapolation outside the range of prices tested. Those questions are the subject of chapter 3 (statistics) and volume II (regression). Remember the approach: **model, write the objective function, differentiate it, set it to zero.**

> 📒 **Practice.** Workbook, chapter 1: application 1.9.

### 1.3.5 Constrained optimization: Lagrange multipliers

In real life we almost never optimize freely: we have a **budget**, a capacity, a maximum weight. We then look for the best choice **among those that satisfy a constraint**.

> 💡 **Intuition.** You want to reach the highest point of a hill, but you must stay on a trail. At the best point of the trail, following it can no longer take you higher: the trail is **tangent to a contour line** of the hill. At that spot, the hill's direction of steepest ascent (the gradient of $f$) is **perpendicular to the trail**, and therefore **parallel to the gradient of the constraint** (which is also perpendicular to the trail).

#### A concrete example

The owner has an advertising budget of \$1,000 to split between two advertising channels, channel A ($x$ dollars) and channel B ($y$ dollars). She estimates the revenue generated as:

$$R(x, y) = 80\sqrt{x} + 120\sqrt{y}.$$

(The square root reflects **diminishing returns**: the first dollars invested bring in more than the last ones.) She wants to maximize $R$ subject to the constraint $x + y = 1000$.

**Lagrange's method.** Introduce a number $\lambda$ (the *multiplier*) and form the **Lagrangian**:

$$\mathcal{L}(x, y, \lambda) = 80\sqrt{x} + 120\sqrt{y} - \lambda\,(x + y - 1000).$$

Set all its partial derivatives to zero:

- $\dfrac{\partial\mathcal{L}}{\partial x} = \dfrac{40}{\sqrt{x}} - \lambda = 0$
- $\dfrac{\partial\mathcal{L}}{\partial y} = \dfrac{60}{\sqrt{y}} - \lambda = 0$
- $\dfrac{\partial\mathcal{L}}{\partial \lambda} = -(x + y - 1000) = 0$ (which gives back the constraint).

> 🧪 **Solving by hand.** The first two equations give $\dfrac{40}{\sqrt{x}} = \dfrac{60}{\sqrt{y}}$, so $\sqrt{y} = 1.5\sqrt{x}$, that is, $y = 2.25\,x$. Substituting into the constraint: $x + 2.25\,x = 1000$, so
>
> $$x = \frac{1000}{3.25} \approx 307.7\ \text{dollars}, \qquad y = 2.25\,x \approx 692.3\ \text{dollars}.$$
>
> Revenue: $80\sqrt{307.7} + 120\sqrt{692.3} \approx 1{,}403.3 + 3{,}157.4 = 4{,}560.7$ dollars.

> 📐 **Why this method works.** Along the constraint we can write $y = 1000 - x$ and see $R$ as a function of a single variable. At the maximum its derivative vanishes, which can be written $\nabla R \cdot \mathbf{t} = 0$, where $\mathbf{t}$ is the direction of the trail: $\nabla R$ is perpendicular to the trail. But so is the gradient of $g(x,y) = x + y - 1000$. Two vectors perpendicular to the same direction (in two dimensions) are parallel: $\nabla R = \lambda\,\nabla g$. That is exactly what the equations $\partial\mathcal{L}/\partial x = \partial\mathcal{L}/\partial y = 0$ say. $\blacksquare$

A numerical solver, then an exhaustive search along the constraint, give the same result as the formula: $x = 307.7$, $y = 692.3$ and a revenue of \$4,560.70.

```python hide
from scipy.optimize import minimize

R2 = lambda v: 80 * np.sqrt(v[0]) + 120 * np.sqrt(v[1])

res = minimize(lambda v: -R2(v), x0=[500, 500], method="SLSQP",
               bounds=[(1e-6, None), (1e-6, None)],
               constraints=[{"type": "eq", "fun": lambda v: v[0] + v[1] - 1000}])
print("SLSQP solver      : x = %.1f, y = %.1f, revenue = %.2f" % (res.x[0], res.x[1], -res.fun))

grid = np.linspace(1, 999, 9981)
values = [R2([g, 1000 - g]) for g in grid]
i = int(np.argmax(values))
print("exhaustive search : x = %.1f, y = %.1f, revenue = %.2f" % (grid[i], 1000 - grid[i], values[i]))

x_th = 1000 / 3.25
print("formula           : x = %.1f, y = %.1f, revenue = %.2f" % (x_th, 1000 - x_th, R2([x_th, 1000 - x_th])))
```
<!--output-->
```text
SLSQP solver      : x = 307.7, y = 692.3, revenue = 4560.70
exhaustive search : x = 307.7, y = 692.3, revenue = 4560.70
formula           : x = 307.7, y = 692.3, revenue = 4560.70
```

**The multiplier $\lambda$ has a concrete meaning.** At the optimum, $\lambda = 40/\sqrt{x} \approx 40/17.54 \approx 2.28$. This is the **shadow price** of the constraint: **one extra dollar of budget would bring in about \$2.28 of additional revenue**, if the split is re-optimized. Check: raising the budget to \$1,001 actually gains \$2.2798 of revenue, against $\lambda \approx 2.2804$.

```python hide
best = lambda B: R2([B / 3.25, B - B / 3.25])       # optimal split for a budget B
print("actual gain from $1 more:", round(best(1001) - best(1000), 4))
print("lambda multiplier       :", round(40 / np.sqrt(x_th), 4))
```
<!--output-->
```text
actual gain from $1 more: 2.2798
lambda multiplier       : 2.2804
```

This is valuable information for setting a budget: \$1 more of advertising brings in about \$2.28 of revenue. Increasing the budget therefore pays off only if the owner's gross margin is above $1/2.28 \approx 44\%$ (otherwise the extra spending costs more than it earns).

> ✅ **Key takeaways (optimization).**
>
> - Learning = minimizing a loss function. $\arg\min$ denotes the point where the minimum is reached.
> - If the function is **convex**, every local minimum is global. The least-squares loss is convex (Hessian $2\mathbf{X}^\top\mathbf{X}$ positive semidefinite); it has a unique bottom if the columns of $\mathbf{X}$ are independent.
> - Gradient descent: $\boldsymbol{\theta}_{k+1} = \boldsymbol{\theta}_k - \eta\,\nabla f(\boldsymbol{\theta}_k)$. The learning rate $\eta$ must be neither too small (slow) nor too large (divergence: we need $\eta < 2/\lambda_{\max}$ for a quadratic function).
> - **Centering and standardizing** the variables makes the bowl rounder and speeds up the descent considerably.
> - Under a constraint, set the derivatives of the Lagrangian to zero; $\lambda$ measures the marginal value of the constraint.

> 📒 **Practice.** Workbook, chapter 1: application 1.10, exercise 1.7.
