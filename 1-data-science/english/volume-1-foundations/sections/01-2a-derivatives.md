## 1.2 Calculus: measuring change

Linear algebra taught us to describe data. **Calculus** teaches us to describe how things **change**. It is what lets us answer questions such as: "if I raise my price by one dollar, does my revenue go up or down, and by how much?" It rests on two notions: the **derivative** (instantaneous change) and the **integral** (accumulated change).

### 1.2.1 The derivative: how fast a function changes

> 💡 **Intuition.** If a function describes **where you are**, its derivative describes **how fast you are moving**. In a car, the distance traveled is the function; the speedometer shows its derivative. Graphically, the derivative at a point is the **slope of the tangent** to the curve at that point.

#### A function to start with

A **function** assigns to each input value $x$ an output value $f(x)$. Here is the one we will use in this section: the owner's weekly profit on a piece of pottery, as a function of the number $q$ of pieces sold. The more she sells, the more she has to lower the price, and there are \$300 of fixed costs:

$$P(q) = -2q^2 + 80q - 300.$$

For example, $P(20) = -2\cdot 400 + 1600 - 300 = 500$ dollars.

#### First, the idea of a limit

To define the derivative, we need the notion of a **limit**: the value that a quantity *tends toward* as we approach a point, even if we can never reach that point.

> 🧪 **Example.** Consider $f(x) = \dfrac{x^2 - 1}{x - 1}$. It is not defined at $x = 1$ (division by zero). But what happens as $x$ gets close to it? Let us compute a few values (since $x^2-1=(x-1)(x+1)$, we have $f(x)=x+1$ whenever $x\neq1$):

| $x$ | 0.9 | 0.99 | 0.999 | 1.001 | 1.01 | 1.1 |
|---|---|---|---|---|---|---|
| $f(x)$ | 1.9 | 1.99 | 1.999 | 2.001 | 2.01 | 2.1 |

```python hide
import numpy as np

def f(x):
    return (x**2 - 1) / (x - 1)

for x in [0.9, 0.99, 0.999, 1.001, 1.01, 1.1]:
    print(f"x = {x:<6}  f(x) = {f(x):.4f}")
```
<!--output-->
```text
x = 0.9     f(x) = 1.9000
x = 0.99    f(x) = 1.9900
x = 0.999   f(x) = 1.9990
x = 1.001   f(x) = 2.0010
x = 1.01    f(x) = 2.0100
x = 1.1     f(x) = 2.1000
```

We see that $f(x)$ gets closer and closer to **2**. We write $\lim_{x \to 1} f(x) = 2$. A limit describes behavior **near** a point, not at the point itself.

#### Definition of the derivative

How do we measure the slope of a curve at a single point? A slope is measured between two points. So the idea is to take two very close points, $x$ and $x + h$, and look at the slope of the line joining them, the **difference quotient**

$$\frac{f(x + h) - f(x)}{h}.$$

Then let $h$ tend to zero. The **derivative** is the limit, when it exists:

$$f'(x) = \lim_{h \to 0} \frac{f(x + h) - f(x)}{h}.$$

> 🧪 **With numbers.** Take $f(x) = x^2$ at the point $x = 3$ and bring $h$ closer to zero. The difference quotient $\dfrac{(3+h)^2 - 3^2}{h}$ is $7$ for $h=1$, then $6.1$, $6.01$, $6.001$, $6.0001$ for $h = 0.1$, $0.01$, $0.001$, $0.0001$.

```python hide
def square(x):
    return x**2

for h in [1, 0.1, 0.01, 0.001, 0.0001]:
    quotient = (square(3 + h) - square(3)) / h
    print(f"h = {h:<7} difference quotient = {quotient:.4f}")
```
<!--output-->
```text
h = 1       difference quotient = 7.0000
h = 0.1     difference quotient = 6.1000
h = 0.01    difference quotient = 6.0100
h = 0.001   difference quotient = 6.0010
h = 0.0001  difference quotient = 6.0001
```

The values approach **6**. And $2 \times 3 = 6$: the derivative of $x^2$ seems to be $2x$. Let us prove it.

> 📐 **Proof: the derivative of $x^2$ is $2x$.**
>
> $$\frac{(x+h)^2 - x^2}{h} = \frac{x^2 + 2xh + h^2 - x^2}{h} = \frac{2xh + h^2}{h} = 2x + h.$$
>
> As $h \to 0$, this quantity tends to $2x$. So $(x^2)' = 2x$. $\blacksquare$
>
> Note that the numerical values above follow this result exactly: the quotient is $2\cdot 3 + h = 6 + h$, that is, 7, 6.1, 6.01, 6.001, 6.0001.

#### The rules

We do not recompute a limit every time. We use rules, which are worth knowing by heart:

| Function | Derivative | Example |
|---|---|---|
| constant $c$ | $0$ | $(7)' = 0$ |
| $x^n$ | $n\,x^{n-1}$ | $(x^3)' = 3x^2$; $(\sqrt{x})' = \frac{1}{2\sqrt{x}}$ |
| $e^{x}$ | $e^{x}$ | |
| $\ln x$ | $\dfrac1x$ | |
| sum $f + g$ | $f' + g'$ | $(x^2 + 5x)' = 2x + 5$ |
| multiple $c\,f$ | $c\,f'$ | $(4x^3)' = 12x^2$ |
| product $f\,g$ | $f'g + fg'$ | $(x\,e^x)' = e^x + x\,e^x$ |
| composition $f(g(x))$ | $f'(g(x))\cdot g'(x)$ | see below |

The last rule, the **chain rule**, is the most important one for what follows: it is what makes the training of every neural network work. It says: *differentiate the outside without touching the inside, then multiply by the derivative of the inside.*

> 🧪 **Example.** $h(x) = (3x + 1)^2$. The outside is "square", the inside is $3x + 1$.
>
> $$h'(x) = \underbrace{2\,(3x+1)}_{\text{derivative of the outside}} \times \underbrace{3}_{\text{derivative of the inside}} = 6(3x+1) = 18x + 6.$$
>
> **Check**: expanding, $h(x) = 9x^2 + 6x + 1$, whose derivative is $18x + 6$. ✔
>
> Another example, which will soon be useful: $\dfrac{d}{dx}\,e^{-0.5x} = -0.5\,e^{-0.5x}$ (the inside is $-0.5x$, whose derivative is $-0.5$).

To **check** a derivative computed by hand (or hunt down a mistake), compare it with a numerical derivative, the slope between $x - h$ and $x + h$ for a very small $h$ (the "central difference"):

$$f'(x) \approx \frac{f(x+h) - f(x-h)}{2h}, \qquad h \approx 10^{-6}.$$

For $x^3$ at $x=2$, $(3x+1)^2$ at $x=1$, $e^{-0.5x}$ at $x=2$ and $\ln(2x)$ at $x=4$, this formula gives back the exact derivatives ($12$, $24$, $-0.1839$, $0.25$) to within six decimal places.

```python hide
def numerical_derivative(f, x, h=1e-6):
    return (f(x + h) - f(x - h)) / (2 * h)

tests = [
    ("x^3 at x = 2",       lambda x: x**3,             2.0, 3 * 2.0**2),
    ("(3x+1)^2 at x = 1",  lambda x: (3 * x + 1)**2,   1.0, 6 * (3 * 1.0 + 1)),
    ("exp(-0.5x) at x = 2", lambda x: np.exp(-0.5 * x), 2.0, -0.5 * np.exp(-1.0)),
    ("ln(2x) at x = 4",    lambda x: np.log(2 * x),    4.0, 1 / 4.0),
]
for name, function, x0, exact in tests:
    print(f"{name:<20} numerical = {numerical_derivative(function, x0):9.6f}   formula = {exact:9.6f}")
```
<!--output-->
```text
x^3 at x = 2         numerical = 12.000000   formula = 12.000000
(3x+1)^2 at x = 1    numerical = 24.000000   formula = 24.000000
exp(-0.5x) at x = 2  numerical = -0.183940   formula = -0.183940
ln(2x) at x = 4      numerical =  0.250000   formula =  0.250000
```

> ✅ **A good habit.** Every time you differentiate a complicated expression, compare it with a numerical derivative. Sign errors and a forgotten "times the derivative of the inside" are the most common mistakes.

#### A decision example: at what sales level is profit highest?

Back to $P(q) = -2q^2 + 80q - 300$. Let us first look at it for a few values of $q$:

| $q$ | 10 | 15 | 20 | 25 | 30 |
|---|---|---|---|---|---|
| $P(q)$ (dollars) | 300 | 450 | 500 | 450 | 300 |


```python hide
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

Profit rises, reaches a peak, then falls again: it is a parabola that opens downward. **At the peak the tangent is horizontal, so the derivative is zero.** That is the key to optimization. Differentiate:

$$P'(q) = -4q + 80.$$

Solve $P'(q) = 0$: $-4q + 80 = 0$, so $q = 20$ pieces, for a profit of $P(20) = 500$ dollars.

The derivative also has a direct economic reading: it is the **marginal profit**, the approximate gain from one additional piece. At $q = 10$, $P'(10) = -40 + 80 = 40$ dollars. Compare with the true difference: $P(11) - P(10) = 338 - 300 = 38$ dollars.

```python hide
print(f"actual gain from the 11th piece: P(11) - P(10) = ${profit(11) - profit(10)}")
print(f"slope at q = 10                : P'(10) = -4*10 + 80 = ${-4 * 10 + 80}")
```
<!--output-->
```text
actual gain from the 11th piece: P(11) - P(10) = $38
slope at q = 10                : P'(10) = -4*10 + 80 = $40
```

The slope (40) is a good approximation of the actual gain (38): it is exact for an infinitely small change, and approximate for a change of one piece. A numerical search for the maximum, without using the derivative, does find $q = 20$ and a profit of \$500.

```python hide
from scipy.optimize import minimize_scalar

res = minimize_scalar(lambda q: -profit(q), bounds=(0, 40), method="bounded")
print(f"numerical optimum: q = {res.x:.3f}, profit = ${-res.fun:.2f}")
```
<!--output-->
```text
numerical optimum: q = 20.000, profit = $500.00
```

![Weekly profit as a function of the number of pieces sold. At q = 10 the tangent rises with a slope of 40; at q = 20 it is horizontal: this is the peak.](figures/ch01-profit-tangents.png)

#### How do we know whether it is a maximum or a minimum?

A zero derivative flags a **candidate** point, not necessarily a maximum. We then look at the **second derivative** $f''$ (the derivative of the derivative, which measures how the slope itself changes):

- $f''(x) < 0$: the slope is decreasing, the curve is a "hill", it is a **local maximum**;
- $f''(x) > 0$: the slope is increasing, the curve is a "valley", it is a **local minimum**;
- $f''(x) = 0$: we cannot conclude.

Here $P''(q) = -4 < 0$: it is indeed a maximum.

> ⚠️ **Pitfall.** "Zero derivative" does not mean "extremum". For $f(x) = x^3$, we have $f'(0) = 3\cdot 0^2 = 0$, and yet the function only ever increases: at 0 the tangent is horizontal but the curve keeps rising (this is an *inflection point*). Always check with the second derivative, or by comparing values on either side.

> ✅ **Key takeaways (derivative).**
>
> - $f'(x)$ is the slope of the tangent at $x$: the instantaneous rate of change.
> - The five rules to master: powers, sum, multiple, product, chain rule.
> - To optimize: look for $f'(x) = 0$, then check with $f''$.
> - Comparing a derivative done by hand with a numerical one catches mistakes.

> 📒 **Practice.** Workbook, chapter 1: application 1.5, exercise 1.4.
