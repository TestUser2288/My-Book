## 2.2 Random variables and common distributions

Data are **numbers** (an amount, a number of orders, a waiting time), not events. This section introduces the idea of a random variable, then reviews the six distributions that cover most practical situations, each with a question to ask yourself so that you can recognize it.

### 2.2.1 What is a random variable?

> 💡 **Intuition.** So far we have talked about **events** ("the customer buys"). But data are **numbers**: the amount of a basket, the number of orders, the waiting time. A **random variable** (r.v.) is simply **a number whose value depends on chance**. We write it with a capital letter, $X$, and its possible values with lowercase letters, $x$.

Examples in the shop:

- $X$ = number of orders received between 2 p.m. and 3 p.m. (0, 1, 2, 3, …);
- $Y$ = amount in dollars of the next basket (any positive number);
- $B$ = 1 if the next visitor buys, 0 otherwise.

There are two families:

| | **Discrete** variable | **Continuous** variable |
|---|---|---|
| Values | a countable list: 0, 1, 2, … | a whole interval of real numbers |
| Example | number of orders | waiting time, exact amount |
| Description | **probability mass function** $P(X=k)$ | **density** $f(x)$ |
| Probability of an interval | sum of the $P(X=k)$ | **area** under the density (the integral from chapter 1) |

> ⚠️ **A pitfall to know right away.** For a continuous variable, the probability of an **exact** value is **zero**: $P(X=2.5\text{ min})=0$. Have you ever measured a waiting time of *exactly* 2.500000… minutes? Only **intervals** have a probability: $P(2\le X\le3)$. So the density $f(x)$ is *not* a probability: it is a probability *per unit of length* (just as population density is measured in people per km²).

**The cumulative distribution function.** For both families, we can define

$$F(x)=P(X\le x),$$

the probability of staying **at or below** the threshold $x$. It increases from 0 to 1. It is useful for everything: $P(a<X\le b)=F(b)-F(a)$, and the **probability of exceeding** a threshold is $P(X>x)=1-F(x)$. For a continuous variable, $F(x)=\int_{-\infty}^x f(t)\,dt$, and conversely $f=F'$: this is the fundamental theorem from 1.2.3.

To do these calculations without effort, we use the **SciPy** library (`scipy.stats`), which offers the same methods for every distribution:

| Method | Role |
|---|---|
| `.pmf(k)` / `.pdf(x)` | mass (discrete) or density (continuous) |
| `.cdf(x)` | cumulative distribution function $F(x)=P(X\le x)$ |
| `.sf(x)` | "survival" $P(X>x)=1-F(x)$ (more accurate than `1 - cdf`) |
| `.ppf(q)` | **quantile**: the value $x$ such that $F(x)=q$ (inverse of `cdf`) |
| `.rvs(size, random_state)` | **simulate** draws |
| `.mean()`, `.var()`, `.std()` | expected value, variance, standard deviation (section 2.3) |

### 2.2.2 The Bernoulli distribution: yes or no

This is the simplest one: an experiment with **two outcomes**, "success" (1) with probability $p$, "failure" (0) with probability $1-p$.

$$P(B=1)=p,\qquad P(B=0)=1-p.$$

A visitor from social media who buys with probability $p=0.15$ is a Bernoulli(0.15). We write $B\sim\text{Bern}(p)$ (the symbol $\sim$ reads "follows the distribution"). It is the building block of every "yes/no" prediction (click, purchase, fraud, churn).

**Example.** One visitor in five buys: $p=0.2$. Then $P(B=1)=0.2$ and $P(B=0)=0.8$. Notice two properties that will be useful in 2.3: since $B$ only takes the values 0 and 1, we have $B^2=B$, and the mean of $B$ over a large number of visitors is simply the **proportion of buyers**, that is, $p$. This is why a probability can also be read as an observed rate (a conversion rate, for example), and why the shop's decisions rest largely on estimating a single number, $p$.

### 2.2.3 The binomial distribution: counting successes

> 💡 **Intuition.** You repeat the same Bernoulli experiment **$n$ times**, **independently**; the binomial distribution describes the **number of successes**.

The owner receives 20 visitors from an ad; each one buys with probability $p=0.2$, independently of the others. Let $X$ be the number of buyers. What is the probability of getting **exactly 4 buyers**?

> 📐 **Building the formula.** Take one specific configuration, for example: the first 4 visitors buy, the next 16 do not. By independence, its probability is $p^4(1-p)^{16}$. But there are other configurations with 4 buyers: we choose **which** of the 20 visitors buy, which gives $\binom{20}{4}$ ways (section 1.6). Each has **the same** probability $p^4(1-p)^{16}$, and the configurations are mutually exclusive, so we add.
>
> $$P(X=k)=\binom{n}{k}\,p^k\,(1-p)^{n-k},\qquad k=0,1,\dots,n.$$

For $k=4$: $\binom{20}{4}=4845$, so $P(X=4)=4845\times0.2^4\times0.8^{16}\approx0.218$. With SciPy, the same distribution takes one line, and each method in the table answers a question:

```python
from scipy import stats
X = stats.binom(20, 0.2)          # number of buyers among 20 visitors
print("P(X = 4)  =", round(X.pmf(4), 4))
print("P(X >= 6) =", round(X.sf(5), 4))    # sf(5) = P(X > 5)
print("P(X <= 2) =", round(X.cdf(2), 4))
```
<!--output-->
```text
P(X = 4)  = 0.2182
P(X >= 6) = 0.1958
P(X <= 2) = 0.2061
```

Four buyers is the most frequent result (21.8%), which makes sense because $20\times0.2=4$. But **six buyers or more** happens with a probability of almost 20%: an "exceptional" day is not that exceptional. Here is the full shape:

![Binomial and Poisson distributions: the probability of each value.](figures/ch02-discrete-distributions.png)

If we simulate 100,000 days of 20 visitors, the observed frequencies land within a few thousandths of these theoretical values (21.95% of days with exactly 4 buyers, 19.56% with 6 or more).

### 2.2.4 The Poisson distribution: counting rare events

> 💡 **Intuition.** We count **events that occur at random in time or space**: calls to a switchboard, orders per hour, typos per page, breakdowns per month. All we know is the **average rate** $\lambda$ ("3 orders per hour on average").

$$P(X=k)=e^{-\lambda}\frac{\lambda^k}{k!},\qquad k=0,1,2,\dots$$

If the owner receives on average **3 orders per hour**, the probability of **receiving no** order during one hour is $e^{-3}\approx0.0498$, or 5%: about one hour in twenty is completely empty. The probability of receiving **exactly 3** is $e^{-3}\cdot3^3/3!\approx0.224$, and that of receiving **six or more** is about 8.4%: useful for deciding how many people should be packing.

> 📐 **Where the formula comes from: Poisson as a limit of the binomial.** Cut the hour into $n$ very small intervals (say $n=3600$ seconds). In each one, an order arrives with a tiny probability $p=\lambda/n$ (so that the mean $np$ stays equal to $\lambda$). The number of orders is then binomial$(n,\lambda/n)$ and
>
> $$P(X=k)=\binom nk\Bigl(\frac\lambda n\Bigr)^k\Bigl(1-\frac\lambda n\Bigr)^{n-k}
> =\frac{\lambda^k}{k!}\cdot\frac{n(n-1)\cdots(n-k+1)}{n^k}\cdot\Bigl(1-\frac\lambda n\Bigr)^{n}\Bigl(1-\frac\lambda n\Bigr)^{-k}.$$
>
> As $n\to\infty$: the fraction $\frac{n(n-1)\cdots(n-k+1)}{n^k}\to1$ (there are $k$ factors, each tending to 1); $(1-\lambda/n)^n\to e^{-\lambda}$ (the definition of the exponential); $(1-\lambda/n)^{-k}\to1$. What remains is $e^{-\lambda}\lambda^k/k!$. $\blacksquare$

A numerical check confirms that the convergence is fast: for $n=1000$ and $p=0.003$, the binomial and the Poisson distribution with parameter $\lambda=3$ are almost indistinguishable.

| $k$ | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
| Binomial$(1000,\,0.003)$ | 0.04956 | 0.14914 | 0.22415 | 0.22438 | 0.16828 | 0.10087 |
| Poisson$(3)$ | 0.04979 | 0.14936 | 0.22404 | 0.22404 | 0.16803 | 0.10082 |

**Rule of thumb**: when $n$ is large and $p$ small, you can replace Binomial$(n,p)$ with Poisson$(np)$.

### 2.2.5 Continuous variables: the density

For a continuous variable, the distribution is given by a **density** $f$: a nonnegative function whose total area is 1, with

$$P(a\le X\le b)=\int_a^b f(x)\,dx.$$

This is where the integral from chapter 1 comes into its own: a probability is an **area**. Three essential continuous distributions:

![Three continuous distributions: uniform, exponential, normal.](figures/ch02-continuous-distributions.png)

#### The uniform distribution: "no preference"

$X\sim\mathcal{U}(a,b)$: all values in $[a,b]$ are equally likely, with density $\frac1{b-a}$. A customer calls at a time uniformly spread between 0 and 10 minutes past the hour: $P(X\le3)=3/10$. The computer's random generator produces $\mathcal{U}(0,1)$ values; all the other distributions are made from them.

#### The exponential distribution: the waiting time

$X\sim\text{Exp}(\lambda)$ with density $f(x)=\lambda e^{-\lambda x}$ for $x\ge0$. It is the **waiting time** between two events of a Poisson process (we met it in 1.2.3). Its cumulative distribution function is $F(x)=1-e^{-\lambda x}$, so

$$P(X>x)=e^{-\lambda x}.$$

If customers arrive at a rate of $\lambda=0.5$ per minute (one every 2 minutes on average), the probability of waiting **more than 3 minutes** for the next customer is $e^{-0.5\times3}=e^{-1.5}\approx0.223$. The **median** waiting time is $\ln2/\lambda\approx1.39$ min: lower than the mean (2 min), because the exponential distribution is **skewed**, with a few very long waits that pull the mean upward. Nine waits out of ten last less than $\ln10/\lambda\approx4.61$ min.

> 📐 **The memoryless property.** If you have already waited 2 minutes without seeing a customer, the probability of waiting another 3 minutes is **the same** as if you had just arrived. Proof:
>
> $$P(X>s+t\mid X>s)=\frac{P(X>s+t)}{P(X>s)}=\frac{e^{-\lambda(s+t)}}{e^{-\lambda s}}=e^{-\lambda t}=P(X>t).\ \blacksquare$$
>
> The first equality is the definition of conditional probability (because $\{X>s+t\}\subset\{X>s\}$). The process "does not remember" what happened: there is no "delay" to make up. (Counterintuitive for a bus that is supposed to come every 10 minutes, but exact for truly random arrivals.)

#### The normal distribution: the bell curve

$X\sim\mathcal{N}(\mu,\sigma^2)$, with density

$$f(x)=\frac1{\sigma\sqrt{2\pi}}\exp\Bigl(-\frac{(x-\mu)^2}{2\sigma^2}\Bigr).$$

Two parameters: $\mu$ **centers** the bell, $\sigma$ (the standard deviation) measures its **spread**. You meet it everywhere: heights, measurement errors, sample means (we will see why in 2.4).

The shop's daily sales roughly follow $\mathcal{N}(\mu=120,\ \sigma=15)$. There is no closed formula for the cumulative distribution function: we use the computer (`stats.norm(120, 15).sf(150)`, for example). It gives $P(X>150)\approx0.0228$ (about two days in a hundred), $P(105<X<135)\approx0.683$, and 95% of days stay below 144.7 sales.

![Daily sales follow N(120, 15²). A day with more than 150 sales happens about 2 times in 100.](figures/ch02-normal-areas.png)

**Standardizing: the $z$-score.** How do we compare values from different distributions? We measure **how many standard deviations** away from the center we are:

$$z=\frac{x-\mu}{\sigma}.$$

If $X\sim\mathcal{N}(\mu,\sigma^2)$, then $Z=(X-\mu)/\sigma\sim\mathcal{N}(0,1)$, the **standard normal distribution**. A day with 150 sales corresponds to $z=(150-120)/15=2$: two standard deviations above the mean. All normal probabilities come down to those of $\mathcal{N}(0,1)$, for which three landmarks are worth remembering:

| Interval | Probability |
|---|---|
| $\mu\pm1\sigma$ | about **68%** (0.6827) |
| $\mu\pm2\sigma$ | about **95%** (0.9545) |
| $\mu\pm3\sigma$ | about **99.7%** (0.9973) |

The quantile that leaves 2.5% of probability on each side is **1.96**: this number will keep appearing in the confidence intervals of chapter 3.

> 🧪 **A quick "is this normal?" test.** A day with 190 sales ($z=4.67$) would be extraordinarily rare if the distribution really were normal (about 1 chance in 650,000 of being that high). If it happens, the distribution is probably the wrong one, or something special took place (a promotion, a holiday). Spotting values with a very large $|z|$ is the basic method of anomaly detection.

### 2.2.6 Which distribution should you choose?

| Situation | Distribution | Parameters |
|---|---|---|
| a yes/no | Bernoulli | $p$ |
| number of successes in $n$ independent trials | Binomial | $n,\ p$ |
| number of events in an interval, rate $\lambda$ | Poisson | $\lambda$ |
| waiting time between two events | Exponential | $\lambda$ |
| no preference over an interval | Uniform | $a,\ b$ |
| sum of many small effects, measurements | Normal | $\mu,\ \sigma$ |

> ✅ **Key takeaways (random variables and distributions).**
>
> - A random variable is a number that comes from chance. Discrete: we describe $P(X=k)$. Continuous: we describe a density, and probabilities are **areas**.
> - The cumulative distribution function is $F(x)=P(X\le x)$; with `scipy.stats`: `pmf/pdf`, `cdf`, `sf`, `ppf`, `rvs`.
> - Bernoulli (yes/no), binomial (counting successes, $\binom nk p^k(1-p)^{n-k}$), Poisson (rare events, $e^{-\lambda}\lambda^k/k!$).
> - Exponential: waiting time, memoryless. Normal: bell curve, $z$-score, 68-95-99.7 rule.
> - Simulate to check your formulas (see the workbook).

> 📒 **Practice.** Workbook, chapter 2: exercises 2.4 to 2.6.

```python hide
# Checks every number quoted in section 2.2.
import math
import numpy as np
from scipy import stats
X = stats.binom(20, 0.2)
print("C(20,4) =", math.comb(20, 4), "| by hand:", round(math.comb(20, 4) * 0.2**4 * 0.8**16, 4))
print("binomial:", round(X.pmf(4), 4), round(X.sf(5), 4), round(X.cdf(2), 4))
rng = np.random.default_rng(10)
days = rng.binomial(n=20, p=0.2, size=100_000)
print("simulated frequencies X=4 and X>=6:", round((days == 4).mean(), 4), round((days >= 6).mean(), 4))
Y = stats.poisson(mu=3)
print("Poisson(3): P(0) =", round(Y.pmf(0), 4), "| P(3) =", round(Y.pmf(3), 4), "| P(>=6) =", round(Y.sf(5), 4), "| e^-3 =", round(math.exp(-3), 4))
for k in range(6):
    print(f"k={k}: binomial {stats.binom(1000, 0.003).pmf(k):.5f}   Poisson {stats.poisson(3).pmf(k):.5f}")
T = stats.expon(scale=1 / 0.5)
print("exp: P(>3) =", round(T.sf(3), 4), "| median =", round(T.ppf(0.5), 3), "| 90% quantile =", round(T.ppf(0.90), 2))
print("memoryless:", round(T.sf(5) / T.sf(2), 6), round(T.sf(3), 6))
V = stats.norm(120, 15)
print("normal: P(X>150) =", round(V.sf(150), 4), "| P(105<X<135) =", round(V.cdf(135) - V.cdf(105), 4), "| q95 =", round(V.ppf(0.95), 1))
print("68-95-99.7 rule:", [round(stats.norm.cdf(k) - stats.norm.cdf(-k), 4) for k in (1, 2, 3)], "| z_0.975 =", round(stats.norm.ppf(0.975), 3))
z = (190 - 120) / 15
print("z =", round(z, 2), "| P(Z>z) =", f"{stats.norm.sf(z):.2e}", "= 1 chance in", round(1 / stats.norm.sf(z)))
```
<!--output-->
```text
C(20,4) = 4845 | by hand: 0.2182
binomial: 0.2182 0.1958 0.2061
simulated frequencies X=4 and X>=6: 0.2195 0.1956
Poisson(3): P(0) = 0.0498 | P(3) = 0.224 | P(>=6) = 0.0839 | e^-3 = 0.0498
k=0: binomial 0.04956   Poisson 0.04979
k=1: binomial 0.14914   Poisson 0.14936
k=2: binomial 0.22415   Poisson 0.22404
k=3: binomial 0.22438   Poisson 0.22404
k=4: binomial 0.16828   Poisson 0.16803
k=5: binomial 0.10087   Poisson 0.10082
exp: P(>3) = 0.2231 | median = 1.386 | 90% quantile = 4.61
memoryless: 0.22313 0.22313
normal: P(X>150) = 0.0228 | P(105<X<135) = 0.6827 | q95 = 144.7
68-95-99.7 rule: [np.float64(0.6827), np.float64(0.9545), np.float64(0.9973)] | z_0.975 = 1.96
z = 4.67 | P(Z>z) = 1.53e-06 = 1 chance in 653327
```
