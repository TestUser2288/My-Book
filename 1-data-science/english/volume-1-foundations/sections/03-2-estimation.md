## 3.2 Estimation

> 💡 **Intuition.** The population has parameters (an average order value $\mu$, a conversion rate $p$, an arrival rate $\lambda$) that nobody knows. From a **sample**, we build an **estimate**. The formula that turns the sample into an estimate is called an **estimator**. There are always several possible estimators; the question is: **which one should we choose, and how far can we trust it?**

### 3.2.1 An estimator is a random variable

Let $\theta$ be an unknown parameter (any one) and $\hat\theta$ ("theta hat") its estimator. Since the sample is random, **so is** $\hat\theta$: another sample would give another estimate. This is exactly the idea of the sample mean $\bar X_n$ in 2.4.1.

We can **see** it by playing God: let us treat our 400 orders as the *entire* population (whose mean we know) and draw samples of 30 orders from it, recomputing the mean each time.

```python hide
import numpy as np
import pandas as pd
from scipy import stats
from scipy import optimize

rng = np.random.default_rng(11)
population = df["amount"].to_numpy()
print("mean of the 'population':", round(population.mean(), 2))

means = np.array([rng.choice(population, size=30, replace=False).mean() for _ in range(10_000)])
print("mean of the 10,000 sample means            :", round(means.mean(), 2))
print("standard deviation of these means (std err):", round(means.std(), 2))
print("theory sigma/sqrt(n)                       :", round(population.std() / np.sqrt(30), 2))
print("3 random samples:", [round(float(rng.choice(population, 30).mean()), 1) for _ in range(3)])
```
<!--output-->
```text
mean of the 'population': 60.25
mean of the 10,000 sample means            : 60.3
standard deviation of these means (std err): 6.59
theory sigma/sqrt(n)                       : 6.93
3 random samples: [54.2, 59.5, 60.3]
```

Each sample of 30 orders gives a different mean (for example: 54.2, 59.5, 60.3), but **on average** these means land on the true value (60.25), with a spread of around \$7. This spread is the **standard error**: it measures the precision of the estimator. The observed standard error (\$6.59) is close to the theoretical value $\sigma/\sqrt n=6.93$ dollars. (The small gap comes from drawing **without replacement** from a finite population.) Over 10,000 samples, the mean of the means is \$60.30: the estimator is well centered.

### 3.2.2 What makes a good estimator?

We judge an estimator on three criteria, which are easy to grasp if you picture shots at a target:

- **Bias**: $\operatorname{Bias}(\hat\theta)=E[\hat\theta]-\theta$. Are the shots centered on the target, or systematically off to one side? An estimator is **unbiased** if this bias is 0.
- **Variance**: $\operatorname{Var}(\hat\theta)$. Are the shots tightly grouped or scattered?
- **Consistency**: does the estimator converge to $\theta$ as $n\to\infty$? (The law of large numbers guarantees it for the mean.)

A good estimator has both **low bias** and **low variance**. The two are combined in the **mean squared error**:

> 📐 **Bias–variance decomposition.**
> $$\operatorname{MSE}(\hat\theta)=E\bigl[(\hat\theta-\theta)^2\bigr]=\operatorname{Var}(\hat\theta)+\operatorname{Bias}(\hat\theta)^2.$$
>
> *Proof.* Let $m=E[\hat\theta]$. Write $\hat\theta-\theta=(\hat\theta-m)+(m-\theta)$ and expand the square:
> $$E[(\hat\theta-\theta)^2]=E[(\hat\theta-m)^2]+2(m-\theta)\,E[\hat\theta-m]+(m-\theta)^2.$$
> The middle term is zero because $E[\hat\theta-m]=0$. What remains is $\operatorname{Var}(\hat\theta)+(m-\theta)^2$. $\blacksquare$

This formula has a deep consequence, which will come back throughout volume II: **accepting a little bias can reduce the total error if it reduces the variance a lot**. This is the principle of regularization in machine learning.

### 3.2.3 Why divide by $n-1$ for the variance?

We promised this proof (3.1.4 and 2.3.3). Let $X_1,\dots,X_n$ be i.i.d. with mean $\mu$ and variance $\sigma^2$. The "natural" estimator of $\sigma^2$ is $\hat\sigma^2_n=\frac1n\sum(X_i-\bar X)^2$. Is it unbiased?

> 📐 **Calculation.** Bring in $\mu$: $X_i-\bar X=(X_i-\mu)-(\bar X-\mu)$. Then
>
> $$\sum_i(X_i-\bar X)^2=\sum_i(X_i-\mu)^2-n(\bar X-\mu)^2.$$
>
> (Expanding gives $\sum(X_i-\mu)^2-2(\bar X-\mu)\sum(X_i-\mu)+n(\bar X-\mu)^2$, and $\sum(X_i-\mu)=n(\bar X-\mu)$, hence the result.) Take the expected value: $E[(X_i-\mu)^2]=\sigma^2$ and $E[(\bar X-\mu)^2]=\operatorname{Var}(\bar X)=\sigma^2/n$. So
>
> $$E\Bigl[\sum_i(X_i-\bar X)^2\Bigr]=n\sigma^2-n\cdot\frac{\sigma^2}n=(n-1)\,\sigma^2.$$
>
> Therefore $E[\hat\sigma^2_n]=\dfrac{n-1}n\sigma^2<\sigma^2$: the "divide by $n$" estimator **underestimates** the variance. To correct it, we divide by $n-1$:
> $$S^2=\frac1{n-1}\sum_i(X_i-\bar X)^2,\qquad E[S^2]=\sigma^2.\ \blacksquare$$

> 💡 **Why, intuitively?** The data are always closer to **their own** mean $\bar X$ than to the true mean $\mu$ (because $\bar X$ is built precisely to sit at the center of the data). Measuring deviations from $\bar X$ therefore slightly underestimates the deviations from $\mu$. The sample has also "lost a degree of freedom": once $\bar X$ is computed, only $n-1$ values are free, and the last one is forced.

Let us check it by simulation on **very small** samples ($n=5$, true variance equal to 1), where the effect is strongest: over 100,000 samples, dividing by $n$ gives **0.801** on average (theory predicts $(n-1)/n=0.8$), and dividing by $n-1$ gives **1.001**.

```python hide
rng = np.random.default_rng(3)
x = rng.normal(0, 1, size=(100_000, 5))                 # 100,000 samples of size 5
v_n = x.var(axis=1, ddof=0).mean()                      # divided by n
v_n1 = x.var(axis=1, ddof=1).mean()                     # divided by n-1
print("mean of the estimates, dividing by n   :", round(v_n, 3), "  (theory (n-1)/n = 0.8)")
print("mean of the estimates, dividing by n-1 :", round(v_n1, 3))
```
<!--output-->
```text
mean of the estimates, dividing by n   : 0.801   (theory (n-1)/n = 0.8)
mean of the estimates, dividing by n-1 : 1.001
```

![Distribution of the variance estimates over 100,000 samples of size 5: dividing by n, we underestimate on average (0.80); dividing by n−1, we are centered on the true value (1).](figures/ch03-bias-variance.png)

> ⚠️ **A subtle point.** $S^2$ is unbiased for the **variance**, but $S=\sqrt{S^2}$ remains (very slightly) biased for the standard deviation, because the square root is not linear. This bias is negligible in practice.

### 3.2.4 The method of moments

> 💡 **Idea.** The parameters of a distribution can be expressed through its moments (expected value, variance…). The **method of moments** consists in **setting the theoretical moments equal to the observed moments** and solving. It is simple and intuitive.

**Example 1: the arrival rate.** The times (in minutes) between 25 successive orders follow an exponential distribution with unknown parameter $\lambda$. We know that $E[T]=1/\lambda$. Set this equal to the observed mean $\bar t$: $1/\hat\lambda=\bar t$, so $\hat\lambda=1/\bar t$. On 25 waiting times simulated with a true value of $\lambda=0.5$ (a mean of 2 minutes), the observed mean is 1.988 minutes, hence $\hat\lambda=1/1.988\approx0.503$: the estimate is close to the truth.

```python hide
rng = np.random.default_rng(7)
waits = rng.exponential(scale=2.0, size=25)          # true value: lambda = 0.5 per minute (mean 2 min)
print("observed mean            :", round(waits.mean(), 3), "minutes")
print("estimated lambda (1/mean):", round(1 / waits.mean(), 3), "(true value: 0.5)")
```
<!--output-->
```text
observed mean            : 1.988 minutes
estimated lambda (1/mean): 0.503 (true value: 0.5)
```

**Example 2: a distribution with two parameters.** The amounts are modeled by a **Gamma** distribution with shape $k$ and scale $\theta$, with $E[X]=k\theta$ and $\operatorname{Var}(X)=k\theta^2$. Setting these equal to the observed mean $\bar x$ and variance $s^2$ gives two equations: $\hat\theta=s^2/\bar x$ and $\hat k=\bar x^2/s^2$. With $\bar x=60.25$ and the observed variance, we find $\hat k\approx2.51$ and $\hat\theta\approx23.99$.

```python hide
xbar, s2 = m.mean(), m.var()
theta_mom = s2 / xbar
k_mom = xbar**2 / s2
print("Gamma by moments: k =", round(k_mom, 3), "  theta =", round(theta_mom, 2))
```
<!--output-->
```text
Gamma by moments: k = 2.511   theta = 23.99
```

The method of moments is quick, but it is not always the most precise. The next one is the reference.

### 3.2.5 Maximum likelihood

> 💡 **Intuition.** The owner launches a new promotion and observes 7 purchases from 20 visitors. Which value of the conversion rate $p$ makes these data **the most plausible**? If $p$ were 0.05, seeing 7 buyers out of 20 would be very unlikely; if $p$ were 0.9, just as unlikely. Somewhere in between there is a value for which this result is **as unsurprising as possible**: that is the maximum likelihood estimate.

**The likelihood** $L(\theta)$ is the probability (or density) of observing **the data we actually observed**, seen as a function of the parameter $\theta$. For independent observations $x_1,\dots,x_n$:

$$L(\theta)=\prod_{i=1}^n f(x_i;\theta).$$

The maximum likelihood estimator (MLE) is the value $\hat\theta$ that **maximizes** $L(\theta)$. Products are tedious to differentiate and numerically unstable (the product of many tiny probabilities collapses to 0), so we maximize the **logarithm** of the likelihood instead. It turns the product into a sum and has its maximum in the same place (the logarithm is increasing):

$$\ell(\theta)=\ln L(\theta)=\sum_{i=1}^n\ln f(x_i;\theta).$$

This is optimization (section 1.3): differentiate and set to zero.

> 📐 **A complete example: the conversion rate.** We observe $k$ purchases from $n$ visitors. The model is binomial: $L(p)=\binom nk p^k(1-p)^{n-k}$, so
>
> $$\ell(p)=\ln\tbinom nk+k\ln p+(n-k)\ln(1-p).$$
>
> Differentiate: $\ell'(p)=\dfrac kp-\dfrac{n-k}{1-p}$. Setting this to zero: $k(1-p)=(n-k)p\iff k=np$, hence
>
> $$\hat p=\frac kn.$$
>
> The second derivative is $\ell''(p)=-\frac k{p^2}-\frac{n-k}{(1-p)^2}<0$: this is indeed a **maximum**. $\blacksquare$
>
> So the maximum likelihood estimator is simply the **observed proportion**, which is reassuring: the method agrees with common sense.

For $k=7$, $n=20$: $\hat p=0.35$. The figure shows the likelihood and the log-likelihood as functions of $p$; the maximum is reached at $0.35$, and the log-likelihood is a concave, dome-shaped curve, much easier to optimize.

![Likelihood (left) and log-likelihood (right) for 7 purchases from 20 visitors. The maximum is at p = 0.35.](figures/ch03-likelihood.png)

Let us check numerically: a sweep of $p$ over a grid, then an optimizer (the general method when there is no formula), both find $0.35$.

```python hide
k, n_obs = 7, 20
grid = np.linspace(0.001, 0.999, 999)
loglik = stats.binom.logpmf(k, n_obs, grid)
print("maximum on a grid:", round(grid[np.argmax(loglik)], 3))

# optimizer: we minimize the NEGATIVE log-likelihood
res = optimize.minimize_scalar(lambda p: -stats.binom.logpmf(k, n_obs, p), bounds=(0.001, 0.999), method="bounded")
print("optimizer        :", round(res.x, 4))
```
<!--output-->
```text
maximum on a grid: 0.35
optimizer        : 0.35
```

**Other classic examples** (same calculations, to redo as an exercise):

| Model | Maximum likelihood estimator |
|---|---|
| Bernoulli / binomial | $\hat p=\bar x$ (observed proportion) |
| Poisson$(\lambda)$ | $\hat\lambda=\bar x$ |
| Exponential$(\lambda)$ | $\hat\lambda=1/\bar x$ |
| Normal$(\mu,\sigma^2)$ | $\hat\mu=\bar x$; $\hat\sigma^2=\frac1n\sum(x_i-\bar x)^2$ (⚠️ divided by $n$: biased!) |

For the exponential, we get the same formula as with moments. Notice the last row: the MLE of the variance divides by $n$, so it is **slightly biased**. Maximum likelihood is not always unbiased; it has other qualities.

**When there is no formula: numerical optimization.** For the Gamma distribution of the amounts, we cannot solve by hand. We hand the log-likelihood to a numerical optimizer, exactly as in chapter 1 (gradient descent is its ancestor): we give it $-\ell(k,\theta)$ to minimize, starting from the moment estimate. Result: $\hat k=3.001$ and $\hat\theta=20.07$, versus 2.511 and 23.99 by moments. The log-likelihood reached is $-1{,}938.9$, versus $-1{,}942.2$ for the moment parameters.

```python hide
def neg_loglik_gamma(params, x):
    k, theta = params
    if k <= 0 or theta <= 0:
        return np.inf
    return -stats.gamma.logpdf(x, a=k, scale=theta).sum()

res = optimize.minimize(neg_loglik_gamma, x0=[k_mom, theta_mom], args=(m.to_numpy(),), method="Nelder-Mead")
k_mle, theta_mle = res.x
print("Gamma by maximum likelihood: k =", round(k_mle, 3), " theta =", round(theta_mle, 2))
print("Gamma by moments           : k =", round(k_mom, 3), " theta =", round(theta_mom, 2))
print("maximum log-likelihood  :", round(-res.fun, 1))
print("log-likelihood (moments):", round(-neg_loglik_gamma([k_mom, theta_mom], m.to_numpy()), 1))
```
<!--output-->
```text
Gamma by maximum likelihood: k = 3.001  theta = 20.07
Gamma by moments           : k = 2.511  theta = 23.99
maximum log-likelihood  : -1938.9
log-likelihood (moments): -1942.2
```

Maximum likelihood finds parameters with a **higher** log-likelihood than those of the moments (by definition: it is the best *for the observed data*). Here the two approaches give values of the same order (the shape goes from 2.5 to 3.0). Do not forget that a Gamma distribution is only one **model** of the amounts among others (we saw in 3.1.5 that a log-normal distribution also fits well): estimating the parameters does not tell you whether the model is right. Note too that the library can do all of this in one go:

```python
k, loc, theta = stats.gamma.fit(df["amount"], floc=0)    # floc=0: lower bound fixed at 0
print(round(k, 3), round(theta, 2))
```
<!--output-->
```text
3.001 20.07
```

### 3.2.6 Why maximum likelihood is the reference

Under reasonable regularity conditions, the MLE has four remarkable properties, which we will accept without proof:

1. **Consistent**: $\hat\theta\to\theta$ as $n\to\infty$.
2. **Asymptotically normal**: $\hat\theta\approx\mathcal N\bigl(\theta,\ 1/(nI(\theta))\bigr)$ for large $n$, where $I(\theta)$ is the **Fisher information** (the average curvature of the log-likelihood around the maximum: the sharper the peak, the more precise we are).
3. **Asymptotically efficient**: among consistent estimators, it has (almost) the smallest possible variance.
4. **Invariant under reparametrization**: if $\hat\theta$ is the MLE of $\theta$, then $g(\hat\theta)$ is the MLE of $g(\theta)$.

Point 2 gives the **standard error** directly: for the proportion, $I(p)=\frac1{p(1-p)}$, so

$$\operatorname{SE}(\hat p)=\sqrt{\frac{\hat p(1-\hat p)}n}.$$

```python hide
p_hat, n_obs = 7 / 20, 20
se = np.sqrt(p_hat * (1 - p_hat) / n_obs)
print("p hat =", p_hat, "  standard error =", round(se, 3))
print("with 10 times more data (70/200):", round(np.sqrt(0.35 * 0.65 / 200), 3))
```
<!--output-->
```text
p hat = 0.35   standard error = 0.107
with 10 times more data (70/200): 0.034
```

With 20 visitors ($\hat p=0.35$), the standard error is $\sqrt{0.35\times0.65/20}\approx0.107$ (nearly 11 points!): the estimate is very imprecise. With 200 visitors (70 purchases), it falls to 0.034. Estimating is good; **putting a number on the uncertainty of the estimate** is better: that is the subject of the next section.

> ✅ **Key takeaways (estimation).**
>
> - An **estimator** is a formula applied to the sample; it is a random variable whose **bias**, **variance** and **consistency** we study. $\operatorname{MSE}=\operatorname{Var}+\operatorname{Bias}^2$.
> - $\bar X$ is unbiased for $\mu$, and **$S^2$ (divided by $n-1$)** is unbiased for $\sigma^2$ (proof in 3.2.3).
> - **Moments**: set theoretical and observed moments equal. **Maximum likelihood**: maximize $\ell(\theta)=\sum\ln f(x_i;\theta)$; a closed formula if possible, an optimizer otherwise.
> - For a proportion, the MLE is the observed frequency, with standard error $\sqrt{\hat p(1-\hat p)/n}$.
> - The MLE is consistent, asymptotically normal and efficient: it is the standard tool.
>
> 📒 **Practice.** Workbook, chapter 3: application 3.2, exercises 3.2 and 3.3.
