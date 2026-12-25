### 1.2.2 Partial derivatives and the gradient: several variables at once

A data science model rarely has a single parameter: it has two, ten, or a billion. So we need to differentiate functions of **several variables**.

> 💡 **Intuition.** Imagine standing on a foggy hillside, wanting to climb as fast as possible. Under your feet, the ground tilts more in one direction than in the others. The **gradient** is the arrow that shows **the direction of steepest ascent**, and its length tells you how steep it is. To go down, walk in the opposite direction.

#### Partial derivatives

For a function $f(x, y)$, the **partial derivative with respect to $x$**, written $\dfrac{\partial f}{\partial x}$, is found by differentiating with respect to $x$ **while treating $y$ as a constant**. The same goes for $y$.

> 🧪 **Example.** Let $f(x, y) = x^2 + 3y^2$ (a "bowl" that is steeper in the $y$ direction).
>
> $$\frac{\partial f}{\partial x} = 2x, \qquad \frac{\partial f}{\partial y} = 6y.$$
>
> (For $\partial f/\partial x$, the term $3y^2$ is a constant: its derivative is 0.)

The **gradient** is the vector that gathers all the partial derivatives:

$$\nabla f(x, y) = \begin{pmatrix} \partial f/\partial x \\ \partial f/\partial y \end{pmatrix} = \begin{pmatrix} 2x \\ 6y \end{pmatrix}.$$

At $(1, 1)$ we get $\nabla f(1,1) = (2, 6)$: the slope is 3 times steeper in the $y$ direction than in the $x$ direction.

#### Why does the gradient point toward the steepest ascent?

In a direction given by a vector $\mathbf{u}$ of length 1, the slope of $f$ (the **directional derivative**) is

$$D_{\mathbf{u}} f = \nabla f \cdot \mathbf{u}.$$

And we know how to bound that dot product.

> 📐 **Proof.** By the dot product formula from 1.1.1,
>
> $$D_{\mathbf{u}} f = \nabla f \cdot \mathbf{u} = \|\nabla f\|\,\|\mathbf{u}\|\cos\theta = \|\nabla f\|\cos\theta,$$
>
> where $\theta$ is the angle between $\mathbf{u}$ and the gradient. This quantity is largest when $\cos\theta = 1$, that is, when $\mathbf{u}$ points **in the same direction as the gradient**, and the slope is then $\|\nabla f\|$. It is smallest (the steepest descent, with slope $-\|\nabla f\|$) when $\theta = 180^\circ$, that is, in the direction $-\nabla f$. $\blacksquare$
>
> (Notice that this is the same Cauchy-Schwarz inequality as in section 1.1.1.)

Let us check at $(1, 1)$, where $\nabla f = (2, 6)$ and $\|\nabla f\| = \sqrt{40} \approx 6.325$, by computing the slope of $f$ in four directions $\mathbf{u}$ (of length 1), using $\nabla f\cdot\mathbf{u}$:

| Direction | $(1, 0)$ | $(0, 1)$ | along the gradient | opposite to the gradient |
|---|---|---|---|---|
| Slope | $2$ | $6$ | $+6.325$ | $-6.325$ |

(A numerical calculation of the slope using small steps, carried out in parallel, gives the same values.)

```python hide
def f2(x, y):
    return x**2 + 3 * y**2

def gradient_f2(x, y):
    return np.array([2 * x, 6 * y])

g = gradient_f2(1, 1)
print("gradient at (1, 1):", g, "   norm =", round(np.linalg.norm(g), 4))

h = 1e-6
directions = [("direction (1, 0)",        np.array([1.0, 0.0])),
              ("direction (0, 1)",        np.array([0.0, 1.0])),
              ("along the gradient",      g / np.linalg.norm(g)),
              ("opposite to the gradient", -g / np.linalg.norm(g))]
for name, u in directions:
    slope = (f2(1 + h * u[0], 1 + h * u[1]) - f2(1, 1)) / h
    print(f"{name:<24} measured slope = {slope:8.3f}")
```
<!--output-->
```text
gradient at (1, 1): [2 6]    norm = 6.3246
direction (1, 0)         measured slope =    2.000
direction (0, 1)         measured slope =    6.000
along the gradient       measured slope =    6.325
opposite to the gradient measured slope =   -6.325
```

The slope is largest ($\|\nabla f\| = \sqrt{40}$) in the direction of the gradient, and smallest ($-\sqrt{40}$) in the opposite direction. No other direction does better.

![Contour lines of f(x,y) = x² + 3y² (each ellipse is a constant "altitude") and, at each point, the direction of steepest descent (−gradient). The arrows are perpendicular to the contour lines and point down into the bowl.](figures/ch01-gradient-contours.png)

Two facts to remember from this figure: the gradient is **perpendicular to the contour lines**, and **−gradient points downhill**. That is exactly what we will use in 1.3 to walk down to the minimum.

#### An example: the gradient of a line's error

The owner wants to fit a line $y = ax + b$ to three measurements $(x_i, y_i)$: $(1, 2)$, $(2, 3)$ and $(3, 5)$. To measure how good a candidate line is, we use the **sum of squared errors**:

$$L(a, b) = \sum_{i=1}^{3}\bigl(y_i - (a x_i + b)\bigr)^2.$$

This is a function of **two** variables, $a$ and $b$. Let $r_i = y_i - (ax_i + b)$ be the error at point $i$. By the chain rule:

$$\frac{\partial L}{\partial a} = -2\sum_i x_i\, r_i, \qquad \frac{\partial L}{\partial b} = -2\sum_i r_i.$$

> 🧪 **By hand at $(a, b) = (0, 0)$** (the line $y = 0$). The errors are $r = (2, 3, 5)$.
>
> - $L(0,0) = 4 + 9 + 25 = 38$.
> - $\partial L/\partial a = -2\,(1\cdot 2 + 2\cdot 3 + 3\cdot 5) = -2 \times 23 = -46$.
> - $\partial L/\partial b = -2\,(2 + 3 + 5) = -20$.
>
> The gradient $(-46, -20)$ is strongly negative: increasing $a$ and $b$ sharply reduces the error.

```python hide
x = np.array([1.0, 2.0, 3.0])
y = np.array([2.0, 3.0, 5.0])

def loss(a, b):
    return np.sum((y - (a * x + b))**2)

def grad_loss(a, b):
    r = y - (a * x + b)
    return np.array([-2 * np.sum(x * r), -2 * np.sum(r)])

print("loss at (0, 0)      :", loss(0, 0))
print("gradient at (0, 0)  :", grad_loss(0, 0))

# the least-squares line (computed in 1.3): a = 1.5 and b = 1/3
a_opt, b_opt = 1.5, 1 / 3
print("loss at (1.5, 1/3)    :", round(loss(a_opt, b_opt), 4))
print("gradient at (1.5, 1/3):", (grad_loss(a_opt, b_opt).round(10) + 0))
```
<!--output-->
```text
loss at (0, 0)      : 38.0
gradient at (0, 0)  : [-46. -20.]
loss at (1.5, 1/3)    : 0.1667
gradient at (1.5, 1/3): [0. 0.]
```

At the point $(a, b) = (1.5,\;1/3)$ the gradient is **zero**: we are at the bottom of the bowl. By hand: the errors are then $r = (2 - \tfrac{11}{6},\; 3 - \tfrac{10}{3},\; 5 - \tfrac{29}{6}) = (\tfrac16,\,-\tfrac13,\,\tfrac16)$, so $\sum r_i = 0$ and $\sum x_i r_i = \tfrac16 - \tfrac23 + \tfrac12 = 0$, and the loss is $L = \tfrac1{36} + \tfrac19 + \tfrac1{36} = \tfrac16 \approx 0.167$. In 1.3 we will show how to get there automatically.

> ✅ **Key takeaways (gradient).**
>
> - The gradient $\nabla f$ gathers the partial derivatives; it points toward the **steepest ascent** and its norm measures the slope.
> - $-\nabla f$ points toward the steepest **descent**.
> - At a minimum (or a maximum, or a saddle point), the gradient is zero.
> - The chain rule makes computing the gradient of a "sum of squared errors" mechanical: this is the heart of model training.

> 📒 **Practice.** Workbook, chapter 1: application 1.6, exercise 1.5.

### 1.2.3 Integrals: accumulating small changes

> 💡 **Intuition.** The integral is the inverse operation of the derivative. If the derivative gives "the speed at each instant", the **integral** gives "the distance covered over an interval": it **adds up infinitely many small pieces**. Graphically, it is the **area under the curve**.
>
> In data science, the integral is mostly used for one thing: computing **probabilities**. When a quantity is described by a density curve, the probability of an event is the area under the curve over the region concerned.

#### Computing an area with rectangles

The area under a curve $f$ between $a$ and $b$ is written $\displaystyle\int_a^b f(x)\,dx$. **Riemann's** idea: cut the interval into $n$ narrow strips, approximate each strip by a rectangle of height $f(x)$, and add them up. The larger $n$ is, the better the approximation.

> 🧪 **Worked by hand.** Area under $f(x) = x^2$ between 0 and 3, with $n = 3$ rectangles of width 1 (height measured at the right edge): $1\cdot 1^2 + 1 \cdot 2^2 + 1\cdot 3^2 = 1 + 4 + 9 = 14$. This is a rough approximation (the rectangles stick out above the curve). With $n = 6$ rectangles of width $0.5$: $0.5\,(0.5^2 + 1^2 + 1.5^2 + 2^2 + 2.5^2 + 3^2) = 0.5 \times 22.75 = 11.375$. Better! Continuing with more and more rectangles gives:

| $n$ | 3 | 6 | 30 | 300 | 3000 |
|---|---|---|---|---|---|
| approximate area | 14.000 | 11.375 | 9.455 | 9.045 | 9.005 |

```python hide
def riemann(f, a, b, n):
    width = (b - a) / n
    xs = a + width * np.arange(1, n + 1)        # right ends of the strips
    return np.sum(f(xs)) * width

for n in [3, 6, 30, 300, 3000]:
    print(f"n = {n:>4} rectangles: area ≈ {riemann(lambda t: t**2, 0, 3, n):.4f}")
print("exact value: 3^3 / 3 =", 3**3 / 3)
```
<!--output-->
```text
n =    3 rectangles: area ≈ 14.0000
n =    6 rectangles: area ≈ 11.3750
n =   30 rectangles: area ≈ 9.4550
n =  300 rectangles: area ≈ 9.0451
n = 3000 rectangles: area ≈ 9.0045
exact value: 3^3 / 3 = 9.0
```

The approximations converge to **9** (the exact value). The integral *is* that limit.

#### The fundamental theorem: the derivative in reverse

Do we always have to cut things into rectangles? Fortunately not. The **fundamental theorem of calculus** links the integral and the derivative:

> If $F$ is an **antiderivative** of $f$ (that is, $F' = f$), then
> $$\int_a^b f(x)\,dx = F(b) - F(a).$$

> 🧪 **Example.** For $f(x) = x^2$, an antiderivative is $F(x) = x^3/3$ (since $(x^3/3)' = x^2$). So $\int_0^3 x^2\,dx = F(3) - F(0) = 9 - 0 = 9$. ✔ This is the value our rectangles were converging to.

A few antiderivatives worth knowing:

| $f(x)$ | an antiderivative $F(x)$ |
|---|---|
| $x^n$ ($n \ne -1$) | $\dfrac{x^{n+1}}{n+1}$ |
| $e^{kx}$ | $\dfrac{e^{kx}}{k}$ |
| $\dfrac{1}{x}$ | $\ln\lvert x\rvert$ |

> 📐 **Why it works: the idea of the proof.** Let $A(x) = \int_a^x f(t)\,dt$ be the area accumulated up to $x$. When $x$ moves forward by $h$, the area gains a thin strip of width $h$ and height roughly $f(x)$: $A(x+h) - A(x) \approx f(x)\,h$. Dividing by $h$ and letting $h$ tend to 0, we get $A'(x) = f(x)$. So the accumulated area is **an** antiderivative of $f$; two antiderivatives differ only by a constant, which disappears in the difference $F(b) - F(a)$. $\blacksquare$ (A simplified proof, enough for the intuition.)

#### An example: an order within the next three minutes?

On the shop's site, at peak time, an order arrives every 2 minutes on average. We will show in chapter 2 that the waiting time $T$ (in minutes) until the next order follows an **exponential distribution** with rate $\lambda = 0.5$ per minute, whose density is

$$f(t) = \lambda\,e^{-\lambda t} = 0.5\,e^{-0.5\,t}, \qquad t \ge 0.$$

The probability that an order arrives within the next 3 minutes is the area under this curve between 0 and 3.

> 🧪 **By hand.** An antiderivative of $0.5\,e^{-0.5t}$ is $-e^{-0.5t}$ (differentiate: $-(-0.5)e^{-0.5t} = 0.5\,e^{-0.5t}$ ✔). So
>
> $$P(T \le 3) = \bigl[-e^{-0.5\,t}\bigr]_0^3 = -e^{-1.5} - (-e^{0}) = 1 - e^{-1.5} \approx 0.777.$$

```python hide
from scipy.integrate import quad

lam = 0.5
density = lambda t: lam * np.exp(-lam * t)

p_riemann = riemann(density, 0, 3, 3000)
p_quad, _ = quad(density, 0, 3)
print("Riemann rectangles (3000)    :", round(p_riemann, 5))
print("numerical integration (quad) :", round(p_quad, 5))
print("formula  1 - exp(-1.5)       :", round(1 - np.exp(-1.5), 5))

total, _ = quad(density, 0, np.inf)
print("total area under the curve   :", round(total, 5))
```
<!--output-->
```text
Riemann rectangles (3000)    : 0.77668
numerical integration (quad) : 0.77687
formula  1 - exp(-1.5)       : 0.77687
total area under the curve   : 1.0
```

![Density of the waiting time until the next order. The shaded area between 0 and 3 minutes is 0.777: there is about a 78% chance that an order arrives within the next three minutes.](figures/ch01-waiting-density.png)

**Reading the result.** The exact calculation and a numerical integration agree: about a **77.7%** chance. And the **total** area under the curve is 1: this is required of every probability density (the probability that *something* happens is 100%). We will return to these ideas in detail in chapter 2.

> ⚠️ **Pitfall: areas below the axis count as negative.** If $f$ is negative over part of the interval, the integral counts that part with a minus sign. The integral measures an accumulated **signed** quantity, not always a geometric area.

> ✅ **Key takeaways (integral).**
>
> - $\int_a^b f(x)\,dx$ is the (signed) area under the curve between $a$ and $b$: a limit of sums of rectangles.
> - Fundamental theorem: $\int_a^b f = F(b) - F(a)$ where $F' = f$.
> - For a probability density, the area under the curve over a region **is** the probability of that region; the total area is 1.

> 📒 **Practice.** Workbook, chapter 1: application 1.7.
