## 2.4 The law of large numbers and the central limit theorem

These two results are the **reason statistics exists**. The first says: *with enough data, the observed mean gets close to the true value.* The second says: *and the error that remains almost always follows the same bell curve.* Together, they let us turn a sample into a numerical conclusion with a margin of error.

### 2.4.1 The sample mean is itself a random variable

Let us observe $n$ customers and write $X_1,\dots,X_n$ for the amounts of their baskets. These variables are **independent and identically distributed** (we write **i.i.d.**): independent of one another, and drawn from the same distribution, with expected value $\mu$ and variance $\sigma^2$. Their **sample mean** is

$$\bar X_n=\frac{X_1+\dots+X_n}{n}.$$

A crucial point that many beginners miss: **$\bar X_n$ is itself random**. If we take another sample of $n$ customers, we get another mean. What is its distribution? From the properties in section 2.3:

$$E[\bar X_n]=\frac1n\sum E[X_i]=\mu,\qquad \operatorname{Var}(\bar X_n)=\frac1{n^2}\sum\operatorname{Var}(X_i)=\frac{n\sigma^2}{n^2}=\frac{\sigma^2}{n}.$$

- The sample mean is **centered on the true mean** $\mu$ (we say it is **unbiased**).
- Its spread is $\sigma/\sqrt n$, called the **standard error**. It **decreases** as $n$ increases, but only like $1/\sqrt n$: to divide the error by 2, you need **4 times** more data; to divide it by 10, you need 100 times more.

> 💡 **Why is the variance divided by $n$?** When we average, one customer's positive deviations partly offset another's negative deviations. The randomness gets "diluted": it is the same phenomenon as the diversification seen in 2.3.3.

### 2.4.2 The law of large numbers

> 📐 **Statement (weak law of large numbers).** If $X_1,X_2,\dots$ are i.i.d. with expected value $\mu$ and finite variance, then for every $\varepsilon>0$,
>
> $$P\bigl(|\bar X_n-\mu|\ge\varepsilon\bigr)\xrightarrow[n\to\infty]{}0.$$
>
> In words: the probability that the observed mean strays from $\mu$ by $\varepsilon$ or more **tends to 0**.

Let us see it in action on the shop's conversion rate (true value $p=0.205$). Four independent "experiments" observe visitors one by one and record the proportion of buyers as they go:

![Left: the observed proportion settles on the true value, whatever the start. Right: with a Cauchy distribution, the mean never converges.](figures/ch02-lln.png)

At first, the curves are chaotic (with 3 visitors, the proportion is 0, 33% or 67%…); then they **flatten out** around 0.205. That is the law of large numbers.

> 📐 **Proof.** It rests on a very useful inequality.
>
> **Markov's inequality.** For a variable $Y\ge0$ and $a>0$: $P(Y\ge a)\le E[Y]/a$.
> *Proof.* $E[Y]\ge E[Y\cdot\mathbb 1_{Y\ge a}]\ge a\,P(Y\ge a)$. $\blacksquare$
>
> **Chebyshev's inequality.** Apply Markov to $Y=(X-\mu)^2$ with $a=\varepsilon^2$:
> $$P(|X-\mu|\ge\varepsilon)\le\frac{\operatorname{Var}(X)}{\varepsilon^2}.$$
>
> **Conclusion.** Applied to $\bar X_n$, whose variance is $\sigma^2/n$:
> $$P\bigl(|\bar X_n-\mu|\ge\varepsilon\bigr)\le\frac{\sigma^2}{n\,\varepsilon^2}\xrightarrow[n\to\infty]{}0.\ \blacksquare$$

The proof even gives **quantitative** information: the bound decreases like $1/n$. Let us use it. How many visitors must we observe for the measured proportion to be within **±2 points** of the truth with a probability of at least 95%? Here $\sigma^2=p(1-p)=0.163$ and $\varepsilon=0.02$; we want $\dfrac{0.163}{n\times0.0004}\le0.05$, that is

$$n\ \ge\ \frac{0.163}{0.05\times0.0004}=8{,}150.$$

So Chebyshev guarantees the result from about **8,150 visitors** on. This bound is **safe but very pessimistic** (it works for *any* distribution). The central limit theorem, below, will do much better.

> ⚠️ **The gambler's fallacy.** "The roulette wheel has landed on red 5 times, so black is *due*." Wrong: the law of large numbers does **not** say that chance "makes up for" the past. Each draw is independent. It says that the **proportion** settles down because the first draws are **diluted** in a mass of future draws, not because the future corrects the past.

> 🧪 **When it fails: the Cauchy distribution.** The graph on the right shows the running mean of draws from a Cauchy distribution, whose tails are so heavy that it **has no expected value**: gigantic values turn up regularly and wreck the mean. The mean *never* settles down. The moral: the assumptions of a theorem matter. In real data (incomes, file sizes, city populations), **extreme values** can make the mean unstable; we then use the **median**, which is more robust.

### 2.4.3 The central limit theorem

The law of large numbers says *where* the mean is going; the **central limit theorem** (CLT) says *how it fluctuates around that point*.

> 📐 **Statement.** Let $X_1,\dots,X_n$ be i.i.d. with expected value $\mu$ and finite variance $\sigma^2$. Then, when $n$ is large,
>
> $$\frac{\bar X_n-\mu}{\sigma/\sqrt n}\ \approx\ \mathcal N(0,1),\qquad\text{that is,}\qquad \bar X_n\approx\mathcal N\!\Bigl(\mu,\ \frac{\sigma^2}n\Bigr).$$

The reach of this result is astonishing: **whatever the original distribution** (skewed, discrete, strange), the mean of a large number of observations is **approximately normal**. This is why the bell curve is everywhere: *many phenomena are the sum of many small independent effects.*

**Let us see it.** Start from the exponential distribution (very skewed, see 2.2.5) and look at the distribution of the mean of $n=1,2,10,50$ observations, over 20,000 samples. The orange curve is the normal distribution predicted by the CLT.

![Distribution of the sample mean for exponential draws. At n = 1 we see the original distribution; by n = 10 the bell appears; at n = 50 it is almost perfect. The orange curve is the normal distribution predicted by the CLT.](figures/ch02-clt.png)

The same result can be measured with a single number, the **skewness** of the distribution, which is 0 for a perfect bell. On the same simulations (exponential with mean 1, so standard deviation 1):

| $n$ | 1 | 2 | 10 | 50 | 500 |
|---|---:|---:|---:|---:|---:|
| Mean of the means | 0.997 | 1.005 | 0.999 | 1.000 | 0.999 |
| Standard deviation of the means | 1.004 | 0.706 | 0.316 | 0.141 | 0.045 |
| Theory $1/\sqrt n$ | 1.000 | 0.707 | 0.316 | 0.141 | 0.045 |
| Skewness | +2.02 | +1.41 | +0.59 | +0.29 | +0.12 |

We observe three things: the mean stays at 1 (unbiased); the standard deviation follows the $1/\sqrt n$ law; the skewness fades away (from 2 at $n=1$ toward 0).

> 📐 **Idea of the proof (sketch).** We study the **moment generating function** $M(t)=E[e^{tZ}]$ of the standardized variable $Z_n=\sqrt n(\bar X_n-\mu)/\sigma$. By independence, $M_{Z_n}(t)=\bigl[M(t/\sqrt n)\bigr]^n$, where $M$ is that of a single standardized variable. A Taylor expansion gives $M(s)=1+\tfrac{s^2}2+o(s^2)$ (the term in $s$ disappears because the expected value is zero, and the coefficient of $s^2$ is $\operatorname{Var}/2=\tfrac12$). So $M_{Z_n}(t)=\bigl(1+\tfrac{t^2}{2n}+o(1/n)\bigr)^n\to e^{t^2/2}$, which is precisely the moment generating function of $\mathcal N(0,1)$. A complete proof, with characteristic functions, belongs to ➕ measure theory (section 2.5).

### 2.4.4 Three uses of the central limit theorem

**Use 1: a probability about a mean.** The shop's baskets are very skewed (many small purchases, a few big ones); suppose they are exponential with mean \$60, so with standard deviation \$60. The owner looks at the next 40 baskets. What is the probability that their **mean exceeds \$70**?

By the CLT, $\bar X_{40}\approx\mathcal N\bigl(60,\ 60^2/40\bigr)$, with standard error $60/\sqrt{40}\approx9.49$. The $z$-score is $(70-60)/9.49\approx1.05$, hence $P\approx0.146$. A simulation of 200,000 samples of 40 baskets gives 0.148: the normal approximation is very close (it very slightly underestimates the right tail, because of the skewness of the original distribution). Notice what the CLT has done: **without knowing the distribution of the baskets**, only their mean and standard deviation, we have answered a probability question.

**Use 2: how many visitors do we need?** Let us take up the question from 2.4.2 again, with the CLT. The observed proportion is $\hat p\approx\mathcal N\bigl(p,\ p(1-p)/n\bigr)$. With probability 95%, $\hat p$ is within $1.96$ standard errors of $p$ (the famous 1.96 from 2.2.5). So we want

$$1.96\sqrt{\frac{p(1-p)}n}\le\varepsilon\iff n\ge\Bigl(\frac{1.96}{\varepsilon}\Bigr)^2p(1-p)=\Bigl(\frac{1.96}{0.02}\Bigr)^2\times0.163\approx1{,}565.$$

The CLT asks for about **1,565 visitors** instead of 8,150: **5 times fewer**. This is the **sample size** formula used in surveys and A/B tests (chapter 3). A simulation checks that 1,570 visitors are indeed enough: the observed proportion falls within 2 points of the truth in 95.1% of samples.

**Use 3: the normal approximates the binomial.** A binomial is a sum of $n$ Bernoulli variables, so the CLT says that for large $n$, $\text{Bin}(n,p)\approx\mathcal N\bigl(np,\ np(1-p)\bigr)$. With 100 visitors and a 20% conversion rate, what is the probability of getting **at least 30 buyers**? The binomial gives exactly $0.0112$. The normal approximation $\mathcal N(20,\,4^2)$ gives $0.0062$ if we cut at 30, but $0.0088$ with the **continuity correction** (cutting at 29.5 rather than 30): we are replacing discrete bars with a continuous curve, and the "30" bar occupies the interval $[29.5,\,30.5]$, which noticeably improves the approximation.

### 2.4.5 A word of caution

The CLT is an **asymptotic** result: "$\approx$" becomes exact as $n\to\infty$. From what size on is it valid? It depends on the original distribution:

| Original distribution | Sufficient $n$ (rule of thumb) |
|---|---|
| symmetric (uniform, normal) | a few units to 10 |
| moderately skewed (exponential) | about thirty |
| very skewed, heavy tails | hundreds, or even never (if the variance is infinite) |

> ✅ **Key takeaways (LLN and CLT).**
>
> - $\bar X_n$ is a random variable: $E[\bar X_n]=\mu$, $\operatorname{Var}(\bar X_n)=\sigma^2/n$, **standard error** $=\sigma/\sqrt n$. The error decreases like $1/\sqrt n$: four times more data for half the error.
> - **LLN**: $\bar X_n\to\mu$ (proof by Chebyshev). It says nothing about chance "catching up".
> - **CLT**: $\dfrac{\bar X_n-\mu}{\sigma/\sqrt n}\approx\mathcal N(0,1)$ for *any* distribution with finite variance. It is the bridge between probability and statistics.
> - Uses: probabilities about means, sample size $n\ge(1.96/\varepsilon)^2p(1-p)$, normal approximation of the binomial.
> - The assumptions matter: with very heavy tails (Cauchy), none of this works.

> 📒 **Practice.** Workbook, chapter 2: application 2.3 (choosing a sample size), exercise 2.9.

```python hide
# Checks every number quoted in section 2.4.
import numpy as np
from scipy import stats
p = 0.205; sigma2 = p * (1 - p); eps = 0.02
n_cheb = sigma2 / (0.05 * eps**2)
print("sigma2 =", round(sigma2, 4), "| n Chebyshev =", round(n_cheb), "| 0.163/(0.05*0.0004) =", round(0.163 / (0.05 * 0.0004)))
rng = np.random.default_rng(4)
for n in (1, 2, 10, 50, 500):
    m = rng.exponential(1.0, size=(20_000, n)).mean(axis=1)
    print(f"n={n:>3} mean {m.mean():.3f} std {m.std():.3f} theory {1/np.sqrt(n):.3f} skewness {stats.skew(m):+.2f}")
mu, sigma, n = 60, 60, 40
se = sigma / np.sqrt(n)
print("standard error =", round(se, 2), "| z =", round(10 / se, 2), "| CLT P(>70) =", round(stats.norm(mu, se).sf(70), 4))
rng = np.random.default_rng(5)
print("simulated:", round((rng.exponential(60, size=(200_000, n)).mean(axis=1) > 70).mean(), 4))
n_clt = (1.96 / eps) ** 2 * p * (1 - p)
print("n CLT =", round(n_clt), "| ratio =", round(n_cheb / n_clt, 2))
rng = np.random.default_rng(6)
rates = rng.binomial(1570, p, size=100_000) / 1570
print("share within 2 points with n=1570:", round((np.abs(rates - p) <= eps).mean(), 4))
b = stats.binom(100, 0.2)
print("P(X>=30) exact", round(b.sf(29), 4), "| normal with correction", round(stats.norm(20, 4).sf(29.5), 4), "| without", round(stats.norm(20, 4).sf(30), 4))
```
<!--output-->
```text
sigma2 = 0.163 | n Chebyshev = 8149 | 0.163/(0.05*0.0004) = 8150
n=  1 mean 0.997 std 1.004 theory 1.000 skewness +2.02
n=  2 mean 1.005 std 0.706 theory 0.707 skewness +1.41
n= 10 mean 0.999 std 0.316 theory 0.316 skewness +0.59
n= 50 mean 1.000 std 0.141 theory 0.141 skewness +0.29
n=500 mean 0.999 std 0.045 theory 0.045 skewness +0.12
standard error = 9.49 | z = 1.05 | CLT P(>70) = 0.1459
simulated: 0.1477
n CLT = 1565 | ratio = 5.21
share within 2 points with n=1570: 0.9514
P(X>=30) exact 0.0112 | normal with correction 0.0088 | without 0.0062
```
