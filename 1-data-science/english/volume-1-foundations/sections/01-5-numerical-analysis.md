## 1.5 ➕ Going further: numerical analysis

> 🧭 **Optional section.** You can skip it without losing the thread of the book. But if one day your code gives an "almost right" result and you cannot see why, this is where the answer is.

The mathematics of the previous sections works with **exact** numbers. A computer has none: it stores numbers with a **finite** number of digits. **Numerical analysis** studies what difference that makes. The good news: a few experiments are enough to understand it all.

### 1.5.1 Why 0.1 + 0.2 is not equal to 0.3

> 💡 **Intuition.** In base 10, the number $1/3 = 0.3333\ldots$ cannot be written with a finite number of digits. The same is true of $0.1$ in base 2: the computer keeps an **approximation** of it, a very good one but not an exact one.

```python
print(0.1 + 0.2)
print(0.1 + 0.2 == 0.3)
print(f"{0.1:.25f}")
print(f"{0.3:.25f}")
```
<!--output-->
```text
0.30000000000000004
False
0.1000000000000000055511151
0.2999999999999999888977698
```

Python's decimal numbers (type `float`) follow the IEEE 754 standard in **double precision**: 64 bits, or about **16 significant digits**. The gap between 1 and the next representable number, which sets the scale of rounding errors, is called **machine epsilon**; it is about $2.2\times10^{-16}$.

```python hide
import numpy as np
print("machine epsilon:", np.finfo(float).eps)
```
<!--output-->
```text
machine epsilon: 2.220446049250313e-16
```

> ✅ **Golden rule.** **Never** compare two floats with `==`. Test whether they are *close*:

```python
import math
print(math.isclose(0.1 + 0.2, 0.3))
print(np.isclose(0.1 + 0.2, 0.3))
```
<!--output-->
```text
True
True
```

Another trap of the same kind, which we ran into while preparing this book: asking for the base-10 logarithm of 1000.

```python
print(math.log(1000, 10))      # computes log(1000)/log(10): two roundings
print(math.log10(1000))        # dedicated function: exact here
```
<!--output-->
```text
2.9999999999999996
3.0
```

The moral: when a **dedicated** function exists (`log10`, `expm1`, `hypot`…), it is more accurate than the naive formula.

### 1.5.2 Large numbers swallow small ones

Adding a very small number to a very large one may change **nothing**:

```python
print(1e16 + 1 == 1e16)
print(1e15 + 1 == 1e15)
```
<!--output-->
```text
True
False
```

Practical consequence: the **order** of additions matters. Adding $0.1$ a million times does not give exactly 100,000: a loop of successive additions returns $100{,}000.000\,001\,33\ldots$, whereas a "compensated" sum (the `math.fsum` function) returns $100{,}000.0$, exact up to the final rounding.

```python hide
s = 0.0
for _ in range(1_000_000):
    s += 0.1
print(s)
print(math.fsum([0.1] * 1_000_000))     # compensated sum: exact up to the final rounding
```
<!--output-->
```text
100000.00000133288
100000.0
```

### 1.5.3 Catastrophic cancellation

This is the most important trap for a data scientist. When you **subtract two nearly equal numbers**, the leading digits cancel out and all that is left is… rounding noise.

> 💡 **Intuition.** You measure two buildings, 300.00 m and 300.01 m tall, with a ruler accurate to the nearest meter. Their difference (0.01 m) is drowned in the imprecision.

A real example: computing the **variance**. There are two mathematically equivalent formulas:

- the stable formula: $\displaystyle \operatorname{Var} = \frac1n\sum (x_i - \bar{x})^2$;
- the "by hand" formula: $\displaystyle \operatorname{Var} = \overline{x^2} - \bar{x}^2$ (mean of the squares minus the square of the mean).

Let us apply both to revenues of around a billion, with a small spread:

```python
rng = np.random.default_rng(0)
x = 1e9 + rng.normal(0, 1, size=1000)          # mean ~ 1 billion, standard deviation ~ 1

var_stable = np.mean((x - x.mean()) ** 2)
var_naive  = np.mean(x ** 2) - x.mean() ** 2

print("stable formula:", round(var_stable, 6))
print("naive formula :", var_naive)
```
<!--output-->
```text
stable formula: 0.954046
naive formula : -128.0
```

The true variance is about 1. The stable formula finds it (0.95); the naive one gives **−128**, a *negative* variance, which is impossible! It is wrong because $\overline{x^2}\approx 10^{18}$ and $\bar{x}^2\approx 10^{18}$ are two nearly equal numbers whose difference is around 1: we are subtracting 18-digit numbers with only 16 digits of precision.

> ⚠️ **Consequence.** NumPy and pandas use stable algorithms, not the naive formula. The moral: **trust library functions** rather than recoding formulas from a course.

> 📐 **Why, mathematically?** If $a$ and $b$ are known with a relative error $\varepsilon$, their difference $a-b$ has an **absolute** error of about $\varepsilon(|a|+|b|)$, and therefore a **relative** error of $\varepsilon\,\dfrac{|a|+|b|}{|a-b|}$. When $a \approx b$, the quotient is gigantic: the relative error explodes.

### 1.5.4 Conditioning: when a problem is "fragile"

Some problems are inherently sensitive: a minuscule change in the data changes the answer a lot. This sensitivity is measured by the **condition number** of a matrix,

$$\kappa(\mathbf{A}) = \frac{\sigma_{\max}}{\sigma_{\min}},$$

the ratio of its largest to its smallest singular value (section 1.1.4). If $\kappa$ is large, the matrix is "almost singular": this is exactly the case of the **multicollinearity** seen in 1.1.

Here is a system $\mathbf{A}\mathbf{x}=\mathbf{b}$ whose two equations are almost identical:

```python
A = np.array([[1.0, 1.0],
              [1.0, 1.0001]])
b = np.array([2.0, 2.0001])
print("solution:", np.linalg.solve(A, b))
print("condition number:", round(np.linalg.cond(A)))
```
<!--output-->
```text
solution: [1. 1.]
condition number: 40002
```

Now nudge the right-hand side slightly (a change of $10^{-4}$):

```python
b2 = np.array([2.0, 2.0002])
print("perturbed solution:", np.linalg.solve(A, b2))
```
<!--output-->
```text
perturbed solution: [0. 2.]
```

A change of $0.0001$ in the data **completely changed the solution**: from $(1, 1)$ to $(0, 2)$. The condition number is around 40,000: we can lose 4 to 5 digits of precision.

> ✅ **Rule of thumb.** With $\kappa \approx 10^k$, you lose about $k$ significant digits out of the 16 available.

Two practical consequences:

1. To solve $\mathbf{A}\mathbf{x}=\mathbf{b}$, use `np.linalg.solve(A, b)`, **not** `np.linalg.inv(A) @ b`: it is faster **and** more accurate.
2. Centering and standardizing the variables (1.3.3) lowers the condition number, which partly explains the gain from 335 to 18 iterations: in our example, $\kappa(\mathbf{X}^\top\mathbf{X})$ drops from $46.1$ to $1.5$.

```python hide
x = np.array([1.0, 2.0, 3.0])
X_raw = np.column_stack([x, np.ones(3)])
X_centered = np.column_stack([x - x.mean(), np.ones(3)])
print("kappa(X^T X) raw     :", round(np.linalg.cond(X_raw.T @ X_raw), 1))
print("kappa(X^T X) centered:", round(np.linalg.cond(X_centered.T @ X_centered), 1))
```
<!--output-->
```text
kappa(X^T X) raw     : 46.1
kappa(X^T X) centered: 1.5
```

### 1.5.5 Two classic algorithms

**Newton's method for solving $f(x)=0$.** The idea: replace the curve with its **tangent** (1.2.1) and take the point where the tangent crosses the horizontal axis:

$$x_{k+1} = x_k - \frac{f(x_k)}{f'(x_k)}.$$

To compute $\sqrt{2}$, we look for the zero of $f(x) = x^2 - 2$, with $f'(x) = 2x$, so $x_{k+1} = x_k - \dfrac{x_k^2 - 2}{2x_k}$. Starting from $x_0 = 1$:

| step | $x$ | error |
|---|---|---|
| 0 | 1.000000000000000 | $4.1\times10^{-1}$ |
| 1 | 1.500000000000000 | $8.6\times10^{-2}$ |
| 2 | 1.416666666666667 | $2.5\times10^{-3}$ |
| 3 | 1.414215686274510 | $2.1\times10^{-6}$ |
| 4 | 1.414213562374690 | $1.6\times10^{-12}$ |
| 5 | 1.414213562373095 | 0 |


```python hide
x = 1.0
for k in range(6):
    print(f"step {k}: x = {x:.15f}   error = {abs(x - 2**0.5):.2e}")
    x = x - (x**2 - 2) / (2 * x)
```
<!--output-->
```text
step 0: x = 1.000000000000000   error = 4.14e-01
step 1: x = 1.500000000000000   error = 8.58e-02
step 2: x = 1.416666666666667   error = 2.45e-03
step 3: x = 1.414215686274510   error = 2.12e-06
step 4: x = 1.414213562374690   error = 1.59e-12
step 5: x = 1.414213562373095   error = 0.00e+00
```

The number of correct digits roughly **doubles** at each step (this is called quadratic convergence). Fast square root routines are built on this idea.

**Bisection.** Slower but much more robust: if $f$ is continuous and changes sign between $a$ and $b$, there is a zero between the two. Cut the interval in half, keep the half where the sign changes, and repeat. The error is halved each time.

```python hide
def bisection(f, a, b, tol=1e-10):
    n = 0
    while b - a > tol:
        m = (a + b) / 2
        if f(a) * f(m) <= 0:
            b = m
        else:
            a = m
        n += 1
    return (a + b) / 2, n

root, n = bisection(lambda x: x**2 - 2, 0, 2)
print(f"root = {root:.10f} in {n} steps")
```
<!--output-->
```text
root = 1.4142135624 in 35 steps
```

For $\sqrt{2}$ on the interval $[0, 2]$ with a tolerance of $10^{-10}$, bisection takes 35 steps where Newton takes 5. Newton is fast but can diverge from a bad starting point; bisection is slow but never fails. Libraries offer methods that combine the safety of bisection with faster steps (`scipy.optimize.brentq`).

> ✅ **Key takeaways (numerical analysis).**
>
> - A float has ~16 significant digits; compare with `isclose`, never with `==`.
> - Subtracting two close numbers destroys precision (cancellation): prefer library functions.
> - The condition number $\kappa$ measures how fragile a problem is; you lose about $\log_{10}\kappa$ digits.
> - `solve` rather than `inv`. Centering and standardizing improves conditioning.
> - Newton: fast but temperamental; bisection: slow but safe.

> 📒 **Practice.** Workbook, chapter 1: exercise 1.9.
