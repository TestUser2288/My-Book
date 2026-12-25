# Quick refresher: the basics to have in mind

*A few pages to bring back what you saw in middle school and high school. Nothing here is new, and all of it is used later in the book. If everything looks obvious, go straight to chapter 1.*

## R.1 Fractions and percentages

A **fraction** is a division: $\frac{3}{4}$ means "3 divided by 4", or $0.75$. To add two fractions, put them over the same denominator:

$$\frac{3}{4} + \frac{5}{6} = \frac{3 \times 3}{4 \times 3} + \frac{5 \times 2}{6 \times 2} = \frac{9}{12} + \frac{10}{12} = \frac{19}{12}.$$

A **percentage** is a fraction with denominator 100. "Taking 25% of \$120" means computing $120 \times \frac{25}{100} = 30$ dollars.

> 🧪 **Example (the shop).** An item costs \$240. The owner offers a 15% discount.
>
> - Amount of the discount: $240 \times 0.15 = 36$ dollars.
> - New price: $240 - 36 = 204$ dollars, or directly $240 \times 0.85 = 204$ dollars.
>
> **Tip**: "reducing by 15%" means **multiplying by 0.85**. "Increasing by 19%" (the tax) means multiplying by 1.19.

> ⚠️ **Pitfall.** A 20% increase followed by a 20% decrease does **not** bring you back to the starting price: $100 \to 120 \to 96$. Percentages multiply, they do not add up.

```python hide
price = 100
price = price * 1.20   # +20%
price = price * 0.80   # -20%
print(price)
```
<!--output-->
```text
96.0
```

## R.2 Powers and roots

$a^n$ means "multiply $n$ copies of $a$ together": $2^3 = 2 \times 2 \times 2 = 8$. The rules to know:

$$a^m \times a^n = a^{m+n}, \qquad \frac{a^m}{a^n} = a^{m-n}, \qquad (a^m)^n = a^{mn}, \qquad a^0 = 1, \qquad a^{-n} = \frac{1}{a^n}.$$

The **square root** $\sqrt{a}$ is the positive number whose square is $a$: $\sqrt{49} = 7$. We also have $\sqrt{a} = a^{1/2}$.

> 🧪 **Example.** $2^{10} = 1024$; $10^{-2} = 0.01$; $\sqrt{2} \approx 1.414$. And $2^3 \times 2^4 = 2^7 = 128$, which we can check: $8 \times 16 = 128$.

## R.3 Equations and linear functions

Solving a first-degree equation means isolating the unknown by doing the **same operation on both sides**:

$$2x - 7 = 11 \;\Longrightarrow\; 2x = 18 \;\Longrightarrow\; x = 9.$$

A **linear function** is written $y = ax + b$. The number $a$ is the **slope** (how much $y$ increases when $x$ increases by 1), and $b$ is the **intercept** (the value of $y$ when $x = 0$).

> 🧪 **Example.** The shop's shipping fee is a flat \$5 plus \$0.80 per kilogram. If $x$ is the weight in kilograms:
>
> $$\text{fee}(x) = 0.8\,x + 5.$$
>
> For a 6 kg parcel: $0.8 \times 6 + 5 = 9.8$, or \$9.80. The slope (0.8) is the cost of one more kilogram; the intercept (5) is the flat fee.

This idea, "a slope and an intercept", will come back often: it is the basis of linear regression.

## R.4 The $\sum$ symbol (sum)

In statistics, we add things up all the time. To avoid writing $x_1 + x_2 + \dots + x_n$ every time, we use the capital sigma:

$$\sum_{i=1}^{n} x_i = x_1 + x_2 + \dots + x_n.$$

It reads: "the sum, for $i$ going from 1 to $n$, of the $x_i$". It is exactly a `for` loop that adds.

> 🧪 **Example.** The shop's sales over five days (in dollars): $x_1 = 120,\; x_2 = 80,\; x_3 = 200,\; x_4 = 100,\; x_5 = 150$.
>
> $$\sum_{i=1}^{5} x_i = 120 + 80 + 200 + 100 + 150 = 650 \text{ dollars.}$$
>
> The **mean** is $\bar{x} = \frac{1}{n}\sum_{i=1}^{n} x_i = \frac{650}{5} = 130$ dollars.

```python hide
sales = [120, 80, 200, 100, 150]
total = sum(sales)
mean = total / len(sales)
print(total, mean)
```
<!--output-->
```text
650 130.0
```

Two useful properties (you can check them by writing out the sums):

$$\sum (x_i + y_i) = \sum x_i + \sum y_i, \qquad \sum c\,x_i = c \sum x_i \quad (c \text{ constant}).$$

## R.5 Exponential and logarithm

The **logarithm** answers the question: "*to what power must I raise the base to get this number?*". So $\log_{10}(1000) = 3$, because $10^3 = 1000$.

In data science, we mostly use the **natural logarithm** $\ln$ (base $e \approx 2.718$) and its inverse, the **exponential function** $e^x$. What you need to know:

$$\ln(ab) = \ln a + \ln b, \qquad \ln(a^n) = n \ln a, \qquad \ln(e^x) = x, \qquad e^{a+b} = e^a e^b.$$

> 💡 **Intuition.** The logarithm turns **products into sums**. This is precious: a sum is much easier to handle (and to differentiate) than a product. It is the reason why, later on, we will take the log of products of probabilities to estimate parameters.

> 🧪 **Example.** An investment doubles every 10 years. After 30 years, it has been multiplied by $2^3 = 8$. How many "doublings" does it take to multiply by 1,000? $\log_2(1000) \approx 9.97$, so about 10 doublings.

```python hide
import math
print(math.log10(1000))        # base-10 logarithm
print(math.log2(1000))         # base-2 logarithm
print(math.log(math.e**5))     # ln(e^5)
```
<!--output-->
```text
3.0
9.965784284662087
5.0
```

## R.6 Functions, graphs and equations of lines

A **function** maps each input $x$ to an output $f(x)$. Its **graph** is the curve formed by the points $(x, f(x))$. Some functions we will meet:

| Function | Form | Shape |
|---|---|---|
| linear | $ax + b$ | straight line |
| square | $x^2$ | parabola (a "bowl", with a minimum at 0) |
| exponential | $e^x$ | grows faster and faster |
| logarithm | $\ln x$ | grows more and more slowly |
| square root | $\sqrt{x}$ | grows slowly |

## R.7 A little programming vocabulary

Before reading any code, remember three words:

- a **variable**: a name for a value (`price = 45.0`);
- a **function**: a reusable recipe (`sum([1, 2, 3])` returns 6);
- a **list**: an ordered sequence of values (`[120, 80, 200]`).

The rest will be explained when it appears, and chapter 4 starts again from the very beginning.

## Check yourself

Five short questions, with their answers, are waiting for you in the workbook: if you can answer them, you have everything you need to begin.

> 📒 **Practice.** Workbook, How to use this workbook: quick refresher exercises (0.1 to 0.5).
