# Chapter 3: Statistics

> "Probability goes from the **cause** to the **data**.
> Statistics travels the other way: from the **data** back to the cause."

In chapter 2, we *knew* the distribution (for example, "the conversion rate is 20.5%") and we computed the probability of observing certain data. In real life, it is the reverse: we **observe** data (400 orders) and we want to work out the distribution ("What is the true average order value? Is the Social channel really less profitable than the shop?"). That is the job of **statistics**.

## The path through this chapter

- **3.1 Descriptive statistics**: summarize the data and look at them (mean, median, quantiles, charts) before anything else.
- **3.2 Estimation**: deduce an unknown parameter from a sample (method of moments, maximum likelihood), and judge the quality of an estimator.
- **3.3 Confidence intervals**: give not a single figure, but an honest **range**.
- **3.4 Hypothesis tests**: decide, with a controlled risk, whether an observed effect is real or due to chance (tests on means and proportions, chi-squared, A/B).
- **3.5 p-values, power and multiple testing**: interpret results properly, size an experiment, avoid false positives.
- ➕ **Going further**: surveys (how to sample), and nonparametric methods (when you do not want to assume a distribution).
- **Chapter summary**, then, in the **workbook**, guided applications and solved exercises.

> 💡 **The common thread: a dataset of 400 orders.** Throughout the chapter we work on one and the same table of 400 orders from the shop (channel, amount, delivery time, satisfaction), supplied in `data/orders.csv`. It is **simulated** (fixed seed) so that you can reproduce every calculation, and you will see some very realistic phenomena in it: skewed amounts, differences between channels, a link between delivery time and satisfaction.

> 🧭 **Little code in this chapter.** The formulas, the proofs and the examples worked out by hand carry the content; the numerical results come from calculations run on the dataset (reproducible, and supplied with the book). Code appears only when a short call is instructive: we use `pandas` for tables (studied in detail in section 4.4) and `scipy.stats` for tests. The full simulations and the guided applications are in the **workbook**.


## 3.1 Descriptive statistics

> 💡 **Intuition.** Before modeling, testing or predicting anything, you **look** at the data. Descriptive statistics is the art of summing up a table of several hundred rows in a few numbers and a few *faithful* charts. It is also the best way to spot data entry errors, outliers and surprises **before** they distort an analysis.

### 3.1.1 Population, sample, variables

Two words we will use all the time:

- The **population** is the complete set we are interested in (*all* the shop's orders, past and future).
- The **sample** is the part we have actually observed (our 400 orders).

We compute **statistics** on the sample to learn about the **parameters** of the population, which remain unknown. (We will write $\bar x$ for the sample mean and $\mu$ for the population mean.)

Each column of a table is a **variable**. Its type decides which calculations and which charts make sense:

| Type | Example | Suitable summaries |
|---|---|---|
| **Continuous quantitative** | amount (\$) | mean, median, standard deviation, histogram |
| **Discrete quantitative** | number of items, delivery time in days | same, or the frequency of each value |
| **Nominal categorical** | channel (Social / Website / Shop) | counts, proportions, bar chart |
| **Ordinal categorical** | satisfaction (1 to 5) | counts, median, quantiles (the mean is debatable) |

> ⚠️ **The mean of an ordinal variable** (satisfaction from 1 to 5) is very common but has no strict meaning: is the gap between 1 and 2 the same as between 4 and 5? We compute it anyway, by convention, but with this in mind.

### 3.1.2 The chapter's dataset

The whole chapter rests on **a single table of 400 orders**. It is **simulated** with a fixed seed (so every number in the chapter can be reproduced) and it is supplied in the file `data/orders.csv`. Each row is an order:

| Variable | Type | Content |
|---|---|---|
| `channel` | nominal categorical | sales channel: `Shop`, `Website` or `Social` (social media), drawn with probabilities 25%, 35%, 40% |
| `amount` | continuous quantitative | order amount in \$ (log-normal distribution, higher in the shop) |
| `delivery_days` | discrete quantitative | delivery time in days (0 for pickup in the shop) |
| `satisfaction` | ordinal categorical | rating from 1 to 5, which drops by about 0.18 points per day of delivery time |


The first three things to do with any table: look at its dimensions (400 rows, 4 columns), check the types and the missing values (there are none), then ask for a numerical summary.

```python
import pandas as pd

df = pd.read_csv("data/orders.csv")
print(df.describe().round(2))
```
<!--output-->
```text
       amount  delivery_days  satisfaction
count  400.00         400.00        400.00
mean    60.25           3.29          3.96
std     38.02           2.56          0.80
min      8.60           0.00          1.00
25%     34.18           0.00          3.00
50%     51.00           3.00          4.00
75%     75.82           5.00          5.00
max    255.70          13.00          5.00
```

The `describe()` method gives you everything at once: the number of values (`count`), mean (`mean`), standard deviation (`std`), minimum, quartiles (25%, 50%, 75%) and maximum. There are no missing values. The average amount is about \$60, but the **maximum is over \$250** while the **median** (50%) is about \$51: the distribution is probably **skewed**. Let us look more closely.

### 3.1.3 Measures of location: where is the center?

**The mean** $\bar x=\frac1n\sum x_i$ is the center of gravity. **The median** is the value that splits the sample into two equal halves: 50% of the orders are below it. **The mode** is the most frequent value.

Here is a small example by hand to feel the difference. Five orders: $20,\ 25,\ 30,\ 35,\ 400$ dollars (the last one is a large business purchase). The mean is $(20+25+30+35+400)/5=102$ dollars: no order is anywhere near that figure! The median (the middle value after sorting) is \$30, far more representative of a "typical" order.

> 💡 **Rule of thumb.** The mean is sensitive to extreme values; the median is **robust**. When the distribution is skewed, the mean is pulled toward the long tail: **mean > median** for right skew (the case of amounts, incomes, durations).


The mean (\$60) is clearly above the median (\$51): a few large orders pull the mean upward. The **trimmed mean**, which sets aside the most extreme 10% of values on each side, falls between the two.

**Quantiles** generalize the median: the $q$% quantile is the value below which $q$% of the observations lie. The **quartiles** (25%, 50%, 75%) cut the sample into four equal parts.


The 5, 25, 50, 75 and 95% quantiles are 19.0, 34.2, 51.0, 75.8 and 128.6 dollars respectively. You can read, for example: "95% of orders are below ~\$130", which is very useful information for setting a free-delivery threshold.

### 3.1.4 Measures of spread: how much does it vary?

Two shops with an average order value of \$60 can be very different, if one has orders all between 55 and 65 and the other between 5 and 300.

- **The range**: max − min. Simple, but dictated entirely by two extreme values.
- **The variance** $s^2=\dfrac1{n-1}\sum(x_i-\bar x)^2$ and the **standard deviation** $s=\sqrt{s^2}$.
- **The interquartile range** (IQR): $Q_3-Q_1$, the spread of the middle 50%. Robust.
- **The coefficient of variation** $s/\bar x$: the standard deviation as a proportion of the mean, with no unit, useful for comparing different scales.

> ⚠️ **Why $n-1$ and not $n$?** Pandas and NumPy do not always give the same thing: `pandas` divides by $n-1$ by default, `np.var` by $n$. We prove in 3.2 that $n-1$ is the right version for **estimating** the population variance from a sample. For $n=400$ the difference is tiny, but for $n=5$ it is 25%.


For our amounts: a standard deviation of \$38.02 (with $n-1$) versus \$37.97 (with $n$), a range of \$247.1, an interquartile range of \$41.6. A standard deviation of \$38 for a mean of \$60 gives a coefficient of variation of 0.63 (63%), which is **very spread out** (typical of amounts).

### 3.1.5 Shape: histograms, skewness, box plots

Numbers do not tell the whole story. **The histogram** cuts the axis into bins and counts the observations in each one. The **box plot** sums up the distribution in five numbers: the box runs from the first to the third quartile, the line inside it is the median, and the "whiskers" extend to the last values lying within $1.5\times\text{IQR}$ of the box; points beyond that are flagged as **outliers**.

![Left: histogram of the 400 amounts, with the mean (orange) pulled to the right of the median (violet). Right: box plots of the amount by channel.](figures/ch03-amount-distribution.png)

The histogram shows **right skew**: many small orders, a few very large ones. On the box plot, the shop has higher orders than the website, which in turn is higher than the Social channel. (Is this a real difference or sampling luck? That is the question of 3.4.)

**Skewness** is measured by a number: zero for a symmetric curve, positive for right skew. For our amounts it is **1.75**: clearly to the right. The upper outlier threshold ($Q_3+1.5\times\text{IQR}$) is \$138.3, and 17 orders exceed it.


> 💡 **What should you do with an outlier?** Above all, **do not delete it automatically**. Ask yourself: is it an *error* (a typo: 2,500 instead of 25.00)? Then correct it. Is it a *legitimate* but rare value (a large business customer)? Then keep it and use robust summaries. Outliers are often the most interesting information of all: a fraudster, a breakdown, an opportunity.

**Transforming to restore symmetry.** For very skewed positive variables, the **logarithm** brings the shape closer to a bell.


On our data, skewness goes from 1.75 to −0.07, and the mean and median of the logarithm are 3.92 and 3.93. After the transformation, then, skewness is almost zero and mean ≈ median: the amount approximately follows a **log-normal** distribution (its logarithm is normal). Many economic quantities behave this way, because they result from **multiplying** effects (whereas the normal distribution comes from adding them, by the CLT of 2.4).

### 3.1.6 Categorical variables and comparing groups

For a categorical variable, we count (**counts**) and compute **proportions** (frequencies). To compare groups, we use `groupby`.

```python
print(df.groupby("channel")["amount"].agg(["count", "mean", "median", "std"]).round(1))
```
<!--output-->
```text
         count  mean  median   std
channel                           
Shop       114  74.8    64.8  40.6
Social     138  49.0    41.5  31.1
Website    148  59.5    49.5  38.3
```

The three channels bring in 138, 148 and 114 orders respectively (Social, Website, Shop). Their average order values are about 49, 60 and 75 dollars: the shop leads in value per order. But be careful:

> ⚠️ **An observed difference is not necessarily a real difference.** With 114 to 148 orders per channel, chance alone can create gaps of a few dollars. To know whether the gap between 49 and 75 dollars is "large enough" to be credible, you need a **test** (3.4) or a **confidence interval** (3.3). Descriptive statistics describes; it does not *conclude*.

### 3.1.7 Linking two variables: correlation, and why you should always draw

**Pearson correlation** (2.3.3), computed on the sample, measures the *linear* link between two quantitative variables.

```python
print(df[["amount", "delivery_days", "satisfaction"]].corr().round(2))
```
<!--output-->
```text
               amount  delivery_days  satisfaction
amount           1.00          -0.20          0.07
delivery_days   -0.20           1.00         -0.53
satisfaction     0.07          -0.53          1.00
```

The correlation between delivery time and satisfaction is about −0.53 (Spearman correlation: −0.51, see below): the slower the delivery, the less satisfied the customers, which is common sense. The amount, on the other hand, is only weakly linked to satisfaction (+0.07).

**Spearman correlation** is the Pearson correlation computed on the **ranks** (1st, 2nd, 3rd…). It detects any **monotonic** relationship (not only a linear one) and resists extreme values.


> 🧪 **Anscombe's quartet: why we always draw.** In 1973, the statistician Francis Anscombe built **four datasets** with almost exactly the same means, variances, correlation and regression line… but totally different shapes.


The four sets have the same mean in $x$ (9.00), the same mean in $y$ (7.50), the same correlation to within a thousandth (0.816 or 0.817) and the same regression line ($y=3+0.5\,x$). And yet here they are:

![Anscombe's quartet: same statistics, radically different shapes. I: an ordinary linear relationship. II: a curved relationship. III: one outlier distorts the line. IV: a single point (on the right) creates all the correlation.](figures/ch03-anscombe.png)

> ✅ **Golden rule: draw first, calculate second.** A numerical summary compresses information, and something is lost. Only a chart reveals what was lost.

> ✅ **Key takeaways (descriptive statistics).**
>
> - Population (unknown) vs sample (observed); parameters vs statistics.
> - Location: mean (sensitive to extremes), median (robust), quantiles. Spread: standard deviation ($n-1$), IQR, coefficient of variation.
> - Amounts, incomes, durations: often right-skewed; the logarithm restores symmetry. Do not delete outliers without thinking.
> - Histogram and box plot for the shape; `groupby` to compare groups; Pearson (linear) and Spearman (monotonic) for two variables.
> - **Always plot** (Anscombe). An observed difference is not yet a proven difference.
>
> 📒 **Practice.** Workbook, chapter 3: application 3.1, exercise 3.1.


## 3.2 Estimation

> 💡 **Intuition.** The population has parameters (an average order value $\mu$, a conversion rate $p$, an arrival rate $\lambda$) that nobody knows. From a **sample**, we build an **estimate**. The formula that turns the sample into an estimate is called an **estimator**. There are always several possible estimators; the question is: **which one should we choose, and how far can we trust it?**

### 3.2.1 An estimator is a random variable

Let $\theta$ be an unknown parameter (any one) and $\hat\theta$ ("theta hat") its estimator. Since the sample is random, **so is** $\hat\theta$: another sample would give another estimate. This is exactly the idea of the sample mean $\bar X_n$ in 2.4.1.

We can **see** it by playing God: let us treat our 400 orders as the *entire* population (whose mean we know) and draw samples of 30 orders from it, recomputing the mean each time.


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


![Distribution of the variance estimates over 100,000 samples of size 5: dividing by n, we underestimate on average (0.80); dividing by n−1, we are centered on the true value (1).](figures/ch03-bias-variance.png)

> ⚠️ **A subtle point.** $S^2$ is unbiased for the **variance**, but $S=\sqrt{S^2}$ remains (very slightly) biased for the standard deviation, because the square root is not linear. This bias is negligible in practice.

### 3.2.4 The method of moments

> 💡 **Idea.** The parameters of a distribution can be expressed through its moments (expected value, variance…). The **method of moments** consists in **setting the theoretical moments equal to the observed moments** and solving. It is simple and intuitive.

**Example 1: the arrival rate.** The times (in minutes) between 25 successive orders follow an exponential distribution with unknown parameter $\lambda$. We know that $E[T]=1/\lambda$. Set this equal to the observed mean $\bar t$: $1/\hat\lambda=\bar t$, so $\hat\lambda=1/\bar t$. On 25 waiting times simulated with a true value of $\lambda=0.5$ (a mean of 2 minutes), the observed mean is 1.988 minutes, hence $\hat\lambda=1/1.988\approx0.503$: the estimate is close to the truth.


**Example 2: a distribution with two parameters.** The amounts are modeled by a **Gamma** distribution with shape $k$ and scale $\theta$, with $E[X]=k\theta$ and $\operatorname{Var}(X)=k\theta^2$. Setting these equal to the observed mean $\bar x$ and variance $s^2$ gives two equations: $\hat\theta=s^2/\bar x$ and $\hat k=\bar x^2/s^2$. With $\bar x=60.25$ and the observed variance, we find $\hat k\approx2.51$ and $\hat\theta\approx23.99$.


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


**Other classic examples** (same calculations, to redo as an exercise):

| Model | Maximum likelihood estimator |
|---|---|
| Bernoulli / binomial | $\hat p=\bar x$ (observed proportion) |
| Poisson$(\lambda)$ | $\hat\lambda=\bar x$ |
| Exponential$(\lambda)$ | $\hat\lambda=1/\bar x$ |
| Normal$(\mu,\sigma^2)$ | $\hat\mu=\bar x$; $\hat\sigma^2=\frac1n\sum(x_i-\bar x)^2$ (⚠️ divided by $n$: biased!) |

For the exponential, we get the same formula as with moments. Notice the last row: the MLE of the variance divides by $n$, so it is **slightly biased**. Maximum likelihood is not always unbiased; it has other qualities.

**When there is no formula: numerical optimization.** For the Gamma distribution of the amounts, we cannot solve by hand. We hand the log-likelihood to a numerical optimizer, exactly as in chapter 1 (gradient descent is its ancestor): we give it $-\ell(k,\theta)$ to minimize, starting from the moment estimate. Result: $\hat k=3.001$ and $\hat\theta=20.07$, versus 2.511 and 23.99 by moments. The log-likelihood reached is $-1{,}938.9$, versus $-1{,}942.2$ for the moment parameters.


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


## 3.3 Confidence intervals

> 💡 **Intuition.** Saying "the average order value is \$60.25" is misleading: it suggests a precision we do not have. A better statement is: "the average order value lies, with 95% confidence, between 56.5 and 64.0 dollars". The **confidence interval** (CI) turns a point estimate into an **honest range**, whose width reflects the uncertainty.

### 3.3.1 Building an interval for a mean

Recall what we know (2.4): by the central limit theorem, $\bar X_n\approx\mathcal N(\mu,\ \sigma^2/n)$. So the standardized score $\dfrac{\bar X_n-\mu}{\sigma/\sqrt n}$ approximately follows $\mathcal N(0,1)$, and since $P(-1.96\le Z\le1.96)=0.95$:

> 📐 **Construction.**
>
> $$P\Bigl(-1.96\le\frac{\bar X_n-\mu}{\sigma/\sqrt n}\le1.96\Bigr)=0.95.$$
>
> Isolate $\mu$ in the middle: multiply by $\sigma/\sqrt n$, then subtract $\bar X_n$ and multiply by $-1$ (which reverses the inequalities):
>
> $$P\Bigl(\bar X_n-1.96\frac{\sigma}{\sqrt n}\ \le\ \mu\ \le\ \bar X_n+1.96\frac{\sigma}{\sqrt n}\Bigr)=0.95.$$
>
> The **95% confidence interval** is therefore $\bar x\pm1.96\,\dfrac{\sigma}{\sqrt n}$. $\blacksquare$

It has a structure you absolutely must remember, because you will meet it everywhere:

$$\text{estimate}\ \pm\ \text{(critical value)}\times\text{(standard error)}.$$

**Worked by hand.** On 400 orders, $\bar x=60.25$ dollars and $s=38.02$. The standard error is $38.02/\sqrt{400}=1.90$. The 95% CI is $60.25\pm1.96\times1.90=60.25\pm3.73$, or **[56.5, 64.0]** dollars.

### 3.3.2 What does "95% confidence" mean?

This is the most misunderstood phrase in statistics. It does **not** mean "there is a 95% chance that the true mean is in this particular interval". The true mean $\mu$ is a **fixed** (unknown) number: it is either in there or it is not. What is random is the **interval** (it changes with every sample).

> 💡 **The right reading:** *if we repeated the experiment a very large number of times, with a new sample each time, 95% of the intervals built this way would contain the true value.* The confidence is in the **method**, not in one particular interval.

Let us see it. Sixty samples of 40 orders, a 95% interval for each, and the true mean (known here because we treat our 400 orders as the population) as a dashed line:

![60 confidence intervals at 95%, built from 60 different samples of 40 orders. The intervals in red miss the true mean: about 1 in 20 on average (5 out of 60 here, a normal fluctuation).](figures/ch03-coverage.png)

Now let us measure it precisely: over 20,000 samples of 40 orders, **94.5%** of the intervals contain the true mean, with an average width of \$23.9.


This coverage is close to 95% (slightly less: the distribution of the amounts is skewed and $n=40$ is modest; we will come back to these limits). So the idea holds up.

> ⚠️ **Two misreadings to avoid.**
> 1. "The true value has a 95% chance of being in [56.5, 64.0]": a common way of putting it, strictly wrong in the frequentist approach (in the Bayesian approach, it is correct for a *credible interval*).
> 2. "95% of the **orders** are in this interval": this confuses the precision of the **mean** with the spread of the **data**. The CI of the mean is narrow ([56.5, 64.0]), whereas 90% of the orders lie between 19 and 129 dollars (3.1.3).

### 3.3.3 When the standard deviation is unknown: Student's t distribution

In practice, we do **not** know $\sigma$; we replace it with its estimate $s$. But $s$ is itself random, which adds uncertainty: for small samples, we would miss too often with the value 1.96. William Gosset (who signed as "Student" in 1908, while working for a large brewery) showed that the right distribution for $\dfrac{\bar X-\mu}{S/\sqrt n}$ is **Student's t distribution with $n-1$ degrees of freedom** (if the data are roughly normal).

It is a bell like the normal, but with **heavier tails** (more caution), and it approaches $\mathcal N(0,1)$ as $n$ grows. The 95% critical value:

| Degrees of freedom | 2 | 5 | 10 | 30 | 100 | 1,000 | normal distribution |
|-----------------|-----|-----|-----|-----|-----|-----|-----------|
| Critical value | 4.303 | 2.571 | 2.228 | 2.042 | 1.984 | 1.962 | 1.960 |


With 2 degrees of freedom (3 observations), the critical value is 4.30: the interval is more than twice as wide as with 1.96. From 30 degrees of freedom on, we are close to 2.04; with 400 observations, the difference from 1.96 is imperceptible.

The interval becomes $\bar x\pm t_{n-1,\,0.975}\dfrac{s}{\sqrt n}$. For our 400 orders: $\bar x=60.25$, standard error $=1.90$, $t_{399,\,0.975}=1.966$, hence $60.25\pm1.966\times1.90$, or **[56.51, 63.98]** dollars. One line of `scipy` gives the same result:


```python
xbar, s, n = m.mean(), m.std(ddof=1), len(m)
print(np.round(stats.t.interval(0.95, n - 1, loc=xbar, scale=s / np.sqrt(n)), 2))
```
<!--output-->
```text
[56.51 63.98]
```

**What about each channel?** We repeat the calculation by group:

| Channel | $n$ | Mean | 95% CI |
|---|---|---|---|
| Social | 138 | \$49.0 | [43.8, 54.2] |
| Website | 148 | \$59.5 | [53.3, 65.7] |
| Shop | 114 | \$74.8 | [67.3, 82.4] |


The intervals for the Social channel ([43.8, 54.2]) and the shop ([67.3, 82.4]) are **very far apart**: a serious sign that these two channels really do differ. The website's interval ([53.3, 65.7]) slightly overlaps that of Social but not that of the shop. Be careful: "the intervals overlap" does **not** prove that the means are equal, and even intervals that touch can hide a significant difference. The right method is to build an interval (or a test) for the **difference** itself, which we will do in 3.4.

> 💡 **What makes the width vary.** The half-width is $t\times s/\sqrt n$. It **decreases** as $n$ grows (like $1/\sqrt n$), **increases** as the spread $s$ grows, and **increases** when you demand more confidence (99% gives a wider interval than 95%). Nothing comes for free: more certainty costs precision. For the 400 orders:

| Confidence | 80% | 90% | 95% | 99% |
|---|---|---|---|---|
| Interval (\$) | [57.81, 62.69] | [57.11, 63.38] | [56.51, 63.98] | [55.33, 65.17] |
| Width (\$) | 4.88 | 6.27 | 7.47 | 9.84 |


### 3.3.4 Interval for a proportion

For a conversion rate $\hat p=k/n$, the standard error seen in 3.2.6 is $\sqrt{\hat p(1-\hat p)/n}$, and the approximate interval (known as the **Wald** interval) is

$$\hat p\pm1.96\sqrt{\frac{\hat p(1-\hat p)}n}.$$

For 1,000 visitors of whom 205 buy: $0.205\pm1.96\times0.0128=0.205\pm0.025$, or **[18.0%, 23.0%]**.

But this interval becomes **poor** for small samples or proportions close to 0 or 1. For example, with 0 purchases from 20 visitors, $\hat p=0$ and the Wald interval is $[0,\,0]$: "we are certain that the conversion rate is exactly zero"! Absurd. The **Wilson interval** corrects this: it is centered not on $\hat p$ but on a value slightly "pulled toward 1/2", and it never leaves $[0,1]$. A comparison on four cases:

| Observed | $\hat p$ | Wald | Wilson |
|---|---|---|---|
| 205 out of 1,000 | 0.205 | [0.180, 0.230] | [0.181, 0.231] |
| 7 out of 20 | 0.350 | [0.141, 0.559] | [0.181, 0.567] |
| 0 out of 20 | 0.000 | [0.000, 0.000] | [0.000, 0.161] |
| 2 out of 15 | 0.133 | [0.000, 0.305] | [0.037, 0.379] |


For 1,000 visitors, the two methods agree. For 7/20, the interval is very wide: **[0.18, 0.57]** for Wilson, meaning that 20 visitors allow you to conclude almost nothing. For 0/20, Wilson says that the true rate may be as high as about 16% (the famous "rule of three": with 0 events out of $n$, the upper 95% bound is about $3/n=15\%$).

> ✅ **Practical advice.** For a proportion, use **Wilson** (or an exact method) rather than Wald, unless $n$ is very large and $p$ is far from 0 and 1.

### 3.3.5 When there is no formula: the bootstrap

What if you want an interval for the **median**, a quantile, a ratio, or any other statistic for which you know no standard error formula? The **bootstrap** (Efron, 1979) offers a surprisingly simple and general solution.

> 💡 **Idea.** We cannot draw new samples from the real population, but we can **resample from the sample itself**. We draw $n$ values **with replacement** from our $n$ observations (some appear several times, others not at all), recompute the statistic, and start again thousands of times. The spread of the values obtained mimics the spread we would have seen by sampling the real population.

**The algorithm ("percentile" interval).** It takes only a few lines of code, but the idea is enough:

1. Repeat $B$ times (for example 10,000): draw a sample of size $n$ with replacement; compute the statistic.
2. The 95% interval is formed by the 2.5% and 97.5% percentiles of the $B$ values obtained.


On our 400 orders (10,000 resamples), the bootstrap gives the interval [56.7, 64.0] for the mean, practically the one from Student's formula ([56.5, 64.0]): reassuring. For the **median**, which has no simple formula, it provides an interval (the observed median is \$51.0; 95% CI: [47.3, 55.1] dollars) that we could not have obtained by hand.

> 🧪 **Limits.** The bootstrap assumes that the sample is representative of the population; it works poorly for "extreme" statistics (the maximum), with very small samples, or when observations depend strongly on one another. It remains a basic tool of the data scientist, because it extends to **any** statistic with no mathematical derivation.

### 3.3.6 Choosing a sample size

We can turn the reasoning around: *what precision do we want?* If the owner wants to estimate the average order value to within ±\$2, with 95% confidence and assuming $s\approx38$ dollars, she needs $1.96\times38/\sqrt n\le2$, or

$$n\ge\Bigl(\frac{1.96\,s}{\varepsilon}\Bigr)^2=\Bigl(\frac{1.96\times38}2\Bigr)^2\approx1{,}387\ \text{orders}.$$

For a margin of ±\$1, the same calculation gives 5,548 orders.


Halving the margin takes **4 times more data** (the $1/\sqrt n$ law of 2.4). That is why extra precision quickly becomes very expensive.

> ✅ **Key takeaways (confidence intervals).**
>
> - Universal structure: **estimate ± critical value × standard error**.
> - CI of the mean: $\bar x\pm t_{n-1}\,s/\sqrt n$ (Student). CI of a proportion: prefer **Wilson** to Wald.
> - "95% confidence" means: **the method** captures the true value in 95% of possible samples. It is not a probability about the true value.
> - Width: $\downarrow$ with $n$ (like $1/\sqrt n$); $\uparrow$ with the spread and with the confidence level.
> - **Bootstrap**: resample with replacement to get a CI for any statistic.
> - $n\ge(z\,s/\varepsilon)^2$ to aim for a margin $\varepsilon$.
>
> 📒 **Practice.** Workbook, chapter 3: application 3.3, exercises 3.4 and 3.5.


## 3.4 Hypothesis tests

> 💡 **Intuition: the courtroom.** A hypothesis test works like a trial. We start from the **presumption of innocence** (the hypothesis that "nothing is going on", called $H_0$). We examine the **evidence** (the data). If the evidence is **very unlikely** in a world where the accused is innocent, we **convict** (we reject $H_0$). Otherwise, we **acquit**: that does not prove innocence, it only means that the evidence is not sufficient.

### 3.4.1 Vocabulary and method

- **Null hypothesis $H_0$**: the reference state, "no effect, no difference". For example: "the average order value is \$55".
- **Alternative hypothesis $H_1$**: what we are trying to show. "The average order value is different from \$55" (a **two-sided** test), or "greater than \$55" (a **one-sided** test).
- **Test statistic** $T$: a number computed on the sample that measures the gap between the data and what $H_0$ predicts.
- **Significance level $\alpha$** (often 5%): the risk we accept of being wrong by rejecting $H_0$ when it is true.
- **p-value**: the probability, **if $H_0$ is true**, of getting a result **at least as extreme** as the one observed. Small p-value = the data are surprising under $H_0$.

**The two possible errors.**

| | $H_0$ is true | $H_0$ is false |
|---|---|---|
| **We reject $H_0$** | ❌ **Type I error** (false positive), probability $\alpha$ | ✅ right decision (probability $1-\beta$ = **power**) |
| **We do not reject $H_0$** | ✅ right decision | ❌ **Type II error** (false negative), probability $\beta$ |

We **fix** $\alpha$ in advance, and we try to keep $\beta$ small (this is the question of power, 3.5).

**The recipe in 5 steps**, valid for every test in this chapter:

1. State $H_0$ and $H_1$.
2. Choose $\alpha$ (before looking at the data!).
3. Compute the test statistic.
4. Compute the p-value (or compare with the critical value).
5. Conclude: if $p<\alpha$, **reject** $H_0$; otherwise, **do not reject** it (and never "accept" it).

### 3.4.2 Student's t-test on a mean

> 💡 **The owner's question.** Her target for the average order value was \$55. Do the 400 orders confirm that the average order value **differs** from \$55?

1. $H_0:\mu=55$; $H_1:\mu\neq55$.
2. $\alpha=0.05$.
3. Test statistic (the same construction as in 3.3.3, centered on the value under $H_0$):

$$t=\frac{\bar x-\mu_0}{s/\sqrt n}=\frac{60.25-55}{38.02/\sqrt{400}}=\frac{5.25}{1.90}\approx2.76.$$

Under $H_0$, $t$ follows a Student's t distribution with $n-1=399$ degrees of freedom.

4. The p-value is the probability that such a distribution gives a value **at least as far from 0** as 2.76, on either side: $p=2\,P(T_{399}>2.76)$.


The calculation (`scipy.stats.ttest_1samp` does it in one line) gives $t=2.76$ and $p=0.0061$, the two-sided critical value at 5% being 1.966.

5. **Conclusion.** $p=0.006<0.05$: we reject $H_0$. The average order value is significantly higher than \$55 (it is in fact 60.25; the 95% CI in 3.3.3 was [56.5, 64.0], which does not include 55: **a two-sided test at 5% and a 95% CI say the same thing**).

![Test statistic under H₀. Left: the observed value (2.76) falls in the rejection region (orange tails, 5% in total). Right: a value of 1.10 would fall in the non-rejection region.](figures/ch03-test-rejection.png)

> ⚠️ **"Not rejecting" is not "accepting".** If $p$ had been 0.30, we would have said "the data do not allow us to conclude that $\mu\neq55$", not "$\mu=55$". Absence of evidence is not evidence of absence. (A small sample can fail to detect a large effect: this is the problem of power.)

### 3.4.3 Comparing two groups: Welch's test

> 💡 **The owner's question.** Do customers in the **shop** spend more than those from the **Social** channel? The observed means are 74.8 and 49.0 dollars, a gap of \$25.8. Is this gap credible or due to chance?

We test $H_0:\mu_{\text{shop}}=\mu_{\text{social}}$ against $H_1:\mu_{\text{shop}}\neq\mu_{\text{social}}$. We compare the difference of the means with its standard error. Since the two samples are independent, the variances **add up** (2.3.3):

$$t=\frac{\bar x_{\text{shop}}-\bar x_{\text{social}}}{\sqrt{\dfrac{s_{\text{shop}}^2}{n_{\text{shop}}}+\dfrac{s_{\text{social}}^2}{n_{\text{social}}}}}.$$

This is **Welch's test**, which does not require the two groups to have the same variance (it is the version to use by default; the older Student's test with equal variances is less safe). Here, the difference of the means is \$25.8 and its standard error \$4.64, hence $t=25.8/4.64\approx5.565$. In practice, a single `scipy` instruction does the calculation:


```python
shop = df.loc[df["channel"] == "Shop", "amount"]
social = df.loc[df["channel"] == "Social", "amount"]
res = stats.ttest_ind(shop, social, equal_var=False)     # equal_var=False: Welch's test
print(round(res.statistic, 3), f"{res.pvalue:.1e}", round(res.df, 1))
```
<!--output-->
```text
5.565 8.0e-08 208.4
```

The statistic is $t\approx5.56$ and the p-value is of the order of $10^{-7}$: if the two channels had the same average spending, observing such a large gap would be **almost impossible**. We reject $H_0$.

**A test does not say "by how much".** A tiny p-value says that the effect is *real*, not that it is *large*. A test should always come with a **confidence interval of the difference** and an **effect size**. Here, the 95% CI of the difference is $[16.7,\,34.9]$ dollars and Cohen's $d$ (the gap divided by the pooled standard deviation) is 0.72.


A shop customer spends on average between 17 and 35 dollars more (95% CI). **Cohen's d** (the difference in number of standard deviations) is about 0.7: a "medium to large" effect by the usual conventions (0.2 small, 0.5 medium, 0.8 large).

> 🧪 **What about the skewed distribution?** Student's test assumes means that are roughly normal (which the CLT guarantees for groups of more than a hundred or so observations); it remains correct here. For small, very skewed groups, we test $\log(\text{amount})$ instead, or use a nonparametric test (➕ 3.7). On the logarithmic scale, Welch's test gives $t=6.46$ ($p\approx5\times10^{-10}$): the conclusion holds.


The conclusion is the same. For Website versus Social, $p\approx0.011$: the gap (\$10.5) is also significant at the 5% level, but far less strongly.

**The paired test.** When the two series concern **the same individuals** (before/after), we are not comparing two independent groups: we compute the **difference for each individual** and test whether its mean is zero. Example: 8 parcels whose delivery time was measured before (5, 4, 6, 7, 5, 6, 8, 5 days) and after (4, 4, 5, 6, 5, 5, 6, 4 days) a change of carrier. The differences are 1, 0, 1, 1, 0, 1, 2, 1 (mean 0.875) and the paired test gives $t=3.86$, $p=0.0062$.


The new carrier saves 0.875 days on average ($p\approx0.006$). Ignoring the pairing (as if the groups were independent) would give a much less sensitive test, because we would waste the information that each parcel is compared with itself: here the unpaired test would give $p=0.128$, not significant, instead of 0.006.


### 3.4.4 Test on a proportion

> 💡 **The owner's question.** Historically, the conversion rate was 18%. Out of the last 1,000 visits, 205 led to a purchase (20.5%). Is there a real improvement?

$H_0:p=0.18$ against $H_1:p\neq0.18$. Under $H_0$, the standard error is $\sqrt{p_0(1-p_0)/n}$ (we use the value from $H_0$, not the estimate) and the statistic is

$$z=\frac{\hat p-p_0}{\sqrt{p_0(1-p_0)/n}}=\frac{0.205-0.18}{\sqrt{0.18\times0.82/1000}}=\frac{0.025}{0.01215}\approx2.06.$$

We compare it with the normal distribution (CLT). There is also an **exact** test based on the binomial distribution, with no approximation. The calculation gives $z=2.058$ and $p=0.0396$ with the normal approximation, $p=0.0436$ with the exact test.


The two p-values (0.040 and 0.044) are **just below** 0.05. We reject $H_0$, but only just: this is **moderate** evidence, not overwhelming. A Wilson interval for $p$, [18.1%, 23.1%], narrowly excludes 18%. An honest reading: "there are signs of improvement, to be confirmed with more data".

### 3.4.5 The A/B test: comparing two proportions

This is the most widely used test in web and marketing practice. The owner tries two versions of her product page. Version A (1,000 visitors) brings 120 purchases (12%), version B (1,000 visitors) brings 150 purchases (15%). Is B better?

$H_0:p_A=p_B$. Under $H_0$, the two groups have the same rate, estimated by **pooling** the data: $\hat p=\frac{120+150}{2000}=0.135$. The standard error of the difference is $\sqrt{\hat p(1-\hat p)\bigl(\frac1{n_A}+\frac1{n_B}\bigr)}$ and

$$z=\frac{\hat p_B-\hat p_A}{\sqrt{\hat p(1-\hat p)\bigl(\frac1{n_A}+\frac1{n_B}\bigr)}}=\frac{0.03}{0.01528}\approx1.96,\qquad p=0.0496.$$

The confidence interval of the difference, computed with the unpooled standard error, is $[0.0001,\,0.0599]$.


$p\approx0.0496$: **only just** under the 5% threshold, and the interval of the difference ([0.0, 6 points]) brushes against zero. The conclusion "B is better" is **fragile**. This very common case shows why the 0.05 threshold is not a magic border: 0.0496 and 0.0504 are not two different worlds (we come back to this in 3.5).

### 3.4.6 The chi-squared test: are two categorical variables linked?

> 💡 **The owner's question.** Does the proportion of **satisfied** customers (rating ≥ 4) depend on the sales channel?

We arrange the data in a **contingency table** (counts by channel and by satisfaction):


```python
df["satisfied"] = df["satisfaction"] >= 4
table = pd.crosstab(df["channel"], df["satisfied"])
print(table)
```
<!--output-->
```text
satisfied  False  True 
channel                
Shop           5    109
Social        51     87
Website       45    103
```

$H_0$: channel and satisfaction are **independent**. If that were true, the proportion of satisfied customers would be the same in every channel (and equal to the overall proportion). For each cell, we then compute the **expected count under $H_0$**:

$$E_{ij}=\frac{(\text{total of row }i)\times(\text{total of column }j)}{\text{grand total}}.$$

The chi-squared statistic measures the gap between observed ($O_{ij}$) and expected counts:

$$\chi^2=\sum_{i,j}\frac{(O_{ij}-E_{ij})^2}{E_{ij}}.$$

Under $H_0$, it follows a chi-squared distribution with $(\text{rows}-1)(\text{columns}-1)$ degrees of freedom. The larger the gaps, the larger $\chi^2$.


```python
from scipy.stats import chi2_contingency

chi2, p, dof, expected = chi2_contingency(table)
print(round(chi2, 2), dof, f"{p:.1e}")
```
<!--output-->
```text
38.4 2 4.6e-09
```

The proportions of satisfied customers are 95.6% in the shop, 63.0% on Social and 69.6% on the website. In the shop, there are **109 satisfied customers out of 114** (96%), whereas we would expect about 85 if the channel had no effect (24 more than expected); on Social, only 63% (87 out of 138). The statistic is $\chi^2\approx38$ for 2 degrees of freedom: $p\approx5\times10^{-9}$. We reject independence. **Cramér's V** (0 = independence, 1 = perfect link) is 0.31: a link of medium strength. (Careful: the shop has no delivery time, which probably explains much of the gap; association is not causation.)

> ⚠️ **Condition of validity.** The chi-squared approximation is reliable if **all the expected counts are at least 5**. Otherwise, use Fisher's exact test (`scipy.stats.fisher_exact` for a 2×2 table).

### 3.4.7 How do you choose your test?

| Question | Data | Test |
|---|---|---|
| Is the mean equal to $\mu_0$? | 1 quantitative variable | one-sample Student |
| Do two independent groups have the same mean? | quantitative × 2 groups | **Welch** |
| Before/after on the same individuals? | paired quantitative | paired Student |
| More than 2 groups? | quantitative × $k$ groups | ANOVA (`f_oneway`) or Kruskal-Wallis (➕ 3.7) |
| Is the proportion equal to $p_0$? | 1 binary variable | z (or exact binomial) |
| Are two proportions equal? (A/B) | binary × 2 groups | two-proportion z, or chi-squared |
| Are two categorical variables linked? | categorical × categorical | **chi-squared** (or Fisher) |
| Are two quantitative variables linked? | quantitative × quantitative | correlation test (`pearsonr`, `spearmanr`) |

> ✅ **Key takeaways (hypothesis tests).**
>
> - Set $H_0$ ("nothing is going on"), $H_1$, $\alpha$; compute a test statistic and its **p-value**; reject if $p<\alpha$.
> - Two errors: **type I** (false positive, probability $\alpha$) and **type II** (false negative, probability $\beta$). Power $=1-\beta$.
> - "Not rejecting" ≠ "accepting". A small p-value says that the effect is *real*, not that it is *large*: always give the **CI** of the effect and an **effect size**.
> - Student (one mean), **Welch** (two means), paired, z (proportions), **chi-squared** (two categorical variables).
> - A two-sided test at 5% amounts to checking whether 0 (or the value under $H_0$) is in the 95% CI.
>
> 📒 **Practice.** Workbook, chapter 3: application 3.4, exercises 3.6 to 3.8.


## 3.5 p-values, power and multiple testing

In 3.4, we *used* the p-value. Now let us see how not to misuse it. This is the section that will save you the most real mistakes: a good share of the published "discoveries" that fail to replicate come from what we are about to see.

### 3.5.1 What the p-value really is

> 📐 **Definition.** The **p-value** is the probability, computed **assuming $H_0$ is true**, of getting a test statistic **at least as extreme** as the one observed.

$$p=P\bigl(\text{result as extreme or more so}\ \big|\ H_0\bigr).$$

Notice the direction of the conditioning: it is $P(\text{data}\mid H_0)$ and **not** $P(H_0\mid\text{data})$. We saw in 2.1 that **reversing a condition is the classic mistake**.

To get a feel for it, nothing beats building a world where $H_0$ is true and looking at the p-values you get. Let us simulate 10,000 Student's tests on two groups of 30 individuals **drawn from the same distribution** (so there is no real difference). Result: 4.86% of the p-values are below 0.05, 1.03% below 0.01, and 50.1% below 0.5; their mean is 0.499.


When $H_0$ is true, **the p-value follows a uniform distribution on $[0,1]$**: 5% of tests give $p<0.05$, 1% give $p<0.01$, and so on. That is exactly what "level $\alpha=5\%$" means: **one test in twenty cries wolf** when there is nothing there. This is not a flaw of the test, it is its definition.

And when $H_0$ is **false**? With a real effect ($d=0.8$), 86.5% of tests give $p<0.05$, and the p-values crowd toward 0: in 10 bins of width 0.1, the histogram under $H_0$ is flat (980, 1,008, 1,028, 1,006, 991, 985, 1,036, 964, 1,024, 978), whereas under $H_1$ it is piled up on the left (9,248, 419, 160, 62, 47, 25, 16, 9, 7, 7).


Under $H_0$, the histogram is **flat**; under $H_1$, it is piled up on the left. This is a valuable diagnostic tool: if you test thousands of variables and the histogram of your p-values is flat, there is probably **nothing** to find.

### 3.5.2 What the p-value is not

> ⚠️ **Five common misreadings.** A p-value of 0.03 does **not** mean:
>
> 1. that $H_0$ has a 3% chance of being true;
> 2. that $H_1$ has a 97% chance of being true;
> 3. that the effect is **large** or **important**;
> 4. that you would get $p<0.05$ again if you redid the study (**reproducibility** depends on power);
> 5. that you have a 3% chance of being wrong when you reject $H_0$.

**Point 5 deserves a demonstration**, because its consequences are serious. The real risk of being wrong when you reject depends on the **proportion of hypotheses that are true** to begin with: here again are Bayes' formula from section 2.1 and the base rate fallacy!

> 💡 **Example.** The owner tests 1,000 ideas for improvement (the color of a button, the wording of a promotion, the order of the products…). Realistically, only **10%** have a real effect (100 good ideas, 900 useless ones). Her test has a level of $\alpha=5\%$ and a power of 80%.
>
> - Good ideas detected: $100\times0.80=80$.
> - Useless ideas wrongly "detected": $900\times0.05=45$.
> - In total, 125 "significant" results, of which **45 are false positives**.

$$P(\text{false discovery}\mid\text{significant})=\frac{45}{125}=36\%.$$

More than one "significant" result in three is false, even though $\alpha$ is only 5%! It is the same mechanism as the fraud alert in 2.1.6. This is why we demand stronger evidence for hypotheses that are implausible to begin with ("extraordinary claims require extraordinary evidence").

### 3.5.3 Statistical significance ≠ practical importance

With enough data, **any** difference, however ridiculous, becomes "significant". An extreme example: two versions of a page have conversion rates of 20.00% and 20.10%, measured on 10 million visitors each. The two-proportion test gives $z=5.58$ and $p=2.3\times10^{-8}$: the gap is highly "significant", although the gain is only **0.1 percentage points**.


The p-value is tiny, but the gain is **0.1 points** of conversion. Is it useful? That depends on the cost of the change, not on the p-value. **Always report the effect size and its confidence interval**, never just "$p<0.05$".

### 3.5.4 Power: knowing whether you can see what you are looking for

> 💡 **Intuition.** A test is like a metal detector. A weak detector gives no signal for a small object buried deep: **no signal does not prove there is no object**. **Power** $1-\beta$ is the probability that the test detects an effect (of a given size) **if it really exists**.

Power depends on four things that are linked together:

| Factor | If it... | ...then power |
|---|---|---|
| **Effect size** | grows | increases |
| **Sample size** $n$ | grows | increases |
| **Spread** of the data | shrinks | increases |
| **Level** $\alpha$ | is relaxed (0.10 instead of 0.05) | increases (at the price of more false positives) |

**Back to our A/B test in 3.4.5** (12% versus 15%, 1,000 visitors per version). What was the power of that experiment? Under $H_1$ with $p_A=0.12$ and $p_B=0.15$, the standard error of the difference is $\sqrt{\frac{0.12\times0.88}{1000}+\frac{0.15\times0.85}{1000}}=0.01527$, and the test statistic is centered on $0.03/0.01527\approx1.965$. Power is therefore the probability that this statistic exceeds 1.96:

$$\text{power}=P\bigl(Z>1.96-1.965\bigr)\approx0.50.$$

The exact calculation gives 0.502, and a simulation of 10,000 identical experiments finds 0.495: the formula is right.


Power was only **50%**: even if B really is 3 points better, the experiment had only **one chance in two** of detecting it. The "only just significant" result was therefore as much luck as information. An undersized test is a gamble.

**Sizing the experiment before launching it.** Fix the smallest effect of interest (here +3 points), $\alpha=5\%$ and the desired power (80% is customary), then compute $n$:

$$n\ \text{per group}=\frac{(z_{1-\alpha/2}+z_{1-\beta})^2\,\bigl[p_1(1-p_1)+p_2(1-p_2)\bigr]}{(p_2-p_1)^2}.$$


| Effect to detect | 12% → 17% | 12% → 15% | 12% → 14% | 12% → 13% |
|---|---|---|---|---|
| Visitors per version | 775 | 2,033 | 4,435 | 17,166 |

To detect 3 points with 80% power, you need **about 2,000 visitors per version**, twice what the owner had. To detect 1 point, you need **more than 17,000**. The $1/\text{effect}^2$ law is merciless: dividing the effect by 3 multiplies the requirement by about 9.

![Left: power of an A/B test as a function of the number of visitors, for three effect sizes. Right: if you "peek" at the results more and more often and stop as soon as p < 0.05, the false positive rate explodes (under H₀).](figures/ch03-power.png)

> ⚠️ **Stopping early (*peeking*).** In an online experiment, it is very tempting to look at the results every day and stop as soon as $p<0.05$. The right-hand figure shows what happens: by looking 20 times, **the false positive rate goes from 5% to about 25%**, even though there is *no* real effect. Rule: **fix the sample size in advance and conclude only at the end** (or use sequential methods designed for this).

### 3.5.5 Multiple testing: the trap of endless comparisons

> 💡 **Intuition.** If you roll a die 20 times, you will almost surely get a 6 somewhere. If you run 20 tests at 5%, there are nearly two chances in three that at least one of them will be "significant" by pure luck.

Let us reason as in 2.1.4 ("at least one"): if the 20 tests are independent and all the null hypotheses are true, the probability of getting **at least one false positive** is

$$1-(1-\alpha)^m=1-0.95^{20}\approx0.64.$$

| Number of tests $m$ | 1 | 5 | 10 | 20 | 50 | 100 |
|------------------------------------|-----|-----|-----|-----|-----|-----|
| $P(\text{at least one false positive})$ | 0.050 | 0.226 | 0.401 | 0.642 | 0.923 | 0.994 |


With 100 tests, it is almost certain (99.4%). As soon as you test several variables, segments or metrics, you have to take this into account. It is exactly what happens when people "dig" through a dataset: they look at 40 subgroups and report the one that stands out ("women aged 25 to 34 buy more on Thursdays").

**The classic corrections.** We test $m$ null hypotheses, with p-values $p_1,\dots,p_m$.

- **Bonferroni**: reject $H_i$ if $p_i<\alpha/m$. Simple and very cautious (the **FWER**, the probability of at least one false positive, stays ≤ $\alpha$), but it loses a lot of power when $m$ is large.
- **Holm**: sorts the p-values and applies the thresholds $\alpha/m,\ \alpha/(m-1),\dots$; **always** at least as powerful as Bonferroni, with the same guarantee. The one to prefer.
- **Benjamini–Hochberg (BH)**: no longer controls the risk of *a single* false positive, but the **proportion of false discoveries** among the rejections (the **FDR**, *false discovery rate*). Less strict, much more powerful. Ideal for exploration (screening hundreds of variables).

> 📐 **The Benjamini–Hochberg procedure.** Sort the p-values: $p_{(1)}\le\dots\le p_{(m)}$. Find the largest $k$ such that $p_{(k)}\le\dfrac km\,\alpha$. Reject the hypotheses corresponding to $p_{(1)},\dots,p_{(k)}$.

Let us put them to the test in a realistic simulation: the owner compares 100 product categories between two periods. Among them, **10** have really changed (effect $d=1$) and **90** have not moved. Each comparison uses 40 observations per period. The results are:

| Method | Discoveries | True | False |
|---|---|---|---|
| No correction ($p<0.05$) | 12 | 9 | 3 |
| Bonferroni | 7 | 7 | 0 |
| Holm | 7 | 7 | 0 |
| Benjamini-Hochberg | 9 | 9 | 0 |


How to read this (for this seed): without correction, we "discover" 12 effects, of which **3 are false alarms** (out of 90 null hypotheses, we expect about 4.5 false positives at 5%). Bonferroni and Holm keep only 7, **all true**, but at the cost of having **missed** 3 real effects. Benjamini-Hochberg finds 9 real ones with no false ones here; by construction, it only guarantees that on average the share of false discoveries stays below 5%. The trade-off is clear: the stricter the correction, the fewer mistakes you make, but the more real effects you miss.

> ✅ **Which one in practice?**
> - An important decision, few hypotheses, a costly false positive (launching a product, a treatment): **Holm** (or Bonferroni).
> - Exploring many hypotheses, where the candidates will be checked afterward: **Benjamini-Hochberg**.
> - Best of all: **decide in advance** which question or questions you will test. An exploratory analysis is a source of hypotheses, not a proof.

### 3.5.6 Good practice, in ten lines

1. Write down $H_0$, $H_1$, $\alpha$ and the analysis plan **before** looking at the data.
2. Size the sample for a power of at least 80%.
3. Do not stop as soon as $p<0.05$ (*peeking*).
4. Count **all** the tests you ran, not only the ones that "work", and correct if necessary.
5. Report the **effect size** and a **confidence interval**, not only the p-value.
6. Distinguish statistical significance from practical importance.
7. Do not say "accept $H_0$": say "not enough evidence".
8. Be wary of a "just significant" result (0.04): it is fragile.
9. Clearly mark what is **exploratory** and what is **confirmatory**.
10. Redo the experiment if the decision is important: **replication** is the best evidence.

> ✅ **Key takeaways (p-values, power, multiple testing).**
>
> - $p=P(\text{data as extreme}\mid H_0)$. Under $H_0$, it is **uniform** on $[0,1]$; 5% of tests give $p<0.05$ by chance.
> - It is neither $P(H_0\mid\text{data})$ nor the size of the effect. The false discovery rate depends on the proportion of true hypotheses (Bayes).
> - **Power** $=1-\beta$: depends on the effect, on $n$, on the spread and on $\alpha$. Size the experiment beforehand: $n\propto1/\text{effect}^2$.
> - **Multiple testing**: $1-(1-\alpha)^m$; correct with **Holm** (FWER) or **Benjamini-Hochberg** (FDR). No *peeking*, no *p-hacking*.
>
> 📒 **Practice.** Workbook, chapter 3: application 3.5, exercises 3.9 and 3.10.


## 3.6 ➕ Going further: surveys and sampling

> 🧭 **Optional section.** This whole chapter assumes that the sample is "drawn at random from the population". But **how** do you get such a sample, and what happens when it is not random? Survey theory answers these questions, which are essential for a satisfaction survey, a market study, or any dataset whose collection you do not control.

### 3.6.1 Selection bias: the worst enemy

> 💡 **A lesson from history.** In 1936, the magazine *Literary Digest* predicted Roosevelt's defeat in the American election, based on more than **2 million** replies to its questionnaire. Roosevelt was reelected by a wide margin. At the same time, a young polling institute, with a sample of only about 50,000 people but better chosen, had predicted the victory. The magazine had drawn on its subscribers, telephone directories and car owners: people **better off than the average** voter. No amount of data will fix a sample that **does not represent** the population.

This is the central lesson of this section: **sample size reduces variance, not bias.** A million badly chosen observations give a result that is precise… and wrong.

The most common forms of bias:

| Bias | Mechanism | Example for the shop |
|---|---|---|
| **Selection** | the recruitment method favors certain profiles | email survey: only customers already signed up to the newsletter answer |
| **Nonresponse** | those who answer differ from those who do not | only very happy (or very angry) customers answer |
| **Survivorship** | we observe only those "who remain" | analyzing only customers who are still active overestimates satisfaction |
| **Coverage** | part of the population is not in the database | an online survey ignores customers without Internet access |

### 3.6.2 Simple random sampling

In a **simple random sample** (SRS), every individual in the sampling frame has the **same probability** of being chosen, and all groups of $n$ individuals are equally likely. This is the model behind everything we have done. The estimator of the mean is $\bar x$; when we draw **without replacement** from a population of finite size $N$, the standard error is corrected by the **finite population factor**:

$$\operatorname{SE}(\bar x)=\frac{\sigma}{\sqrt n}\sqrt{1-\frac nN}.$$

If you survey a large share of the population ($n/N$ not negligible), uncertainty falls faster. If $n\ll N$ (the usual case), the factor is almost 1: **what counts is $n$, not the fraction surveyed**. That is why polling 1,000 people works just as well for a country of 10 million inhabitants as for a city of 100,000.

**The margin of error of a survey.** For a proportion estimated at $\hat p$ with $n$ people, the 95% margin of error is $1.96\sqrt{\hat p(1-\hat p)/n}$. It is largest for $\hat p=0.5$, which gives the **rule to remember**: $\text{margin}\approx\dfrac{1}{\sqrt n}$.

| Size $n$ | 100 | 400 | 1,000 | 2,500 | 10,000 |
|---|---|---|---|---|---|
| Maximum margin of error | ±9.8 points | ±4.9 points | ±3.1 points | ±2.0 points | ±1.0 point |
| Rule $1/\sqrt n$ | ±10.0 | ±5.0 | ±3.2 | ±2.0 | ±1.0 |


With 1,000 people: ±3.1 points. To get ±1 point, you need nearly 10,000. That is why national polls usually stop at around 1,000 to 2,000 people. And this margin covers only the **sampling error**: it says nothing about selection bias or nonresponse, which are often larger.

### 3.6.3 Stratified sampling

> 💡 **Intuition.** If the population is made up of groups that are **homogeneous within themselves but different from one another** (the sales channels!), it is a pity to let chance decide how many of each group end up in the sample. So we **divide** the population into **strata** and draw a random sample **within each stratum**, in proportion to its size. This guarantees a faithful representation, and we gain precision.

**The stratified estimator** weights the stratum means by their share of the population: $\bar x_{\text{strat}}=\sum_h W_h\bar x_h$ with $W_h=N_h/N$.

Let us show the gain by simulation. The shop's customer database holds 10,000 people spread over three channels (4,000, 3,500 and 2,500 customers), whose average spending differs clearly. The true average spending of this population is \$56.4. We draw a sample of 200 customers 5,000 times, first at random from the whole database (SRS), then stratifying by channel (80 customers from Social, 70 from the website, 50 from the shop). In both cases, the mean of the estimates is \$56.39; the standard error is \$2.46 for the SRS and \$2.36 for the stratified estimator (8.1% less variance).


Both estimators are **unbiased** (their mean lands on the true value), but the stratified estimator is **more precise**: its standard error (\$2.36) is about 4% lower than that of the SRS (\$2.46), or 8% less variance. The gain is modest here because the differences between channels, though real, remain small compared with the spread *within* each channel. It would be much larger if the strata were very different from one another.

> 📐 **Why it works: decomposing the variance.** The total variance splits into variance **between** strata and variance **within** strata: $\sigma^2=\sigma^2_{\text{between}}+\sigma^2_{\text{within}}$. In an SRS, the random makeup of the sample brings in the uncertainty linked to the variance *between* strata. Stratification **fixes** this makeup, and only the *within* variance remains: the variance of the estimator falls by exactly the "between" share.

**Neyman allocation.** We can go further: instead of allocating in proportion to size, we survey **more** people in the **more heterogeneous** strata (those with a large standard deviation): $n_h\propto N_h\sigma_h$. Here, the shop is the most spread out (the standard deviation of its spending is higher in absolute terms): it would pay to oversample it a little.

### 3.6.4 Other sampling designs

| Design | Principle | Advantage | Drawback |
|---|---|---|---|
| **Systematic** | one individual every $k$ in the list | simple | bias if the list has a periodic pattern |
| **Cluster** | draw whole groups (stores, classes), then survey the entire group | cheap (less travel) | less precise (individuals in a cluster resemble one another) |
| **Multistage** | draw clusters, then individuals within the clusters | practical for very large populations | more complex error calculation |
| **Quota** | fill quotas (age, sex…) without random selection | fast, cheap | no rigorous theory of error |
| **Convenience** | take whoever is available | very easy | **uncontrollable bias** |

Random designs (SRS, stratified, cluster) let you **quantify** the uncertainty; quota and convenience designs do not. One more reason to be wary of social media "polls".

### 3.6.5 Correcting a biased sample: weighting

You do not always choose your sample. The owner sends a satisfaction questionnaire to all her customers; the **replies are unevenly distributed**: shop customers answer very little (they do not leave an email address), those from social media a lot. Among the 300 replies: 150 from the Social channel, 120 from the website and 30 from the shop, whereas the real customer base is split 40% / 35% / 25%.

If we naively average the 300 replies, the shop is **underrepresented** (10% instead of 25%). But shop customers are also the most satisfied: so we **underestimate** overall satisfaction. The solution is to **weight** each reply by $w=\dfrac{\text{share of the population}}{\text{share of the sample}}$ (*post-stratification*). The satisfaction rates by channel are those of 3.4.6 (63%, 70% and 96%). The weights are $0.40/0.50=0.8$ for Social, $0.35/0.40=0.875$ for the website and $0.25/0.10=2.5$ for the shop.

- **Naive mean**: $\dfrac{150\times0.63+120\times0.70+30\times0.96}{300}=\dfrac{207.3}{300}\approx0.691$.
- **Weighted mean** (each channel counts for its true share): $0.40\times0.63+0.35\times0.70+0.25\times0.96=0.737$.


The naive mean (about 69%) underestimates the true value (73.7%); weighting corrects the error. Each reply from the shop "counts as" 2.5 replies (weight 2.5) and each reply from the Social channel as 0.8. (This correction is valid only if, **within each channel**, those who answered and those who did not are comparable: weighting corrects **observable** imbalances, not the ones you do not measure.)

> ✅ **Key takeaways (surveys).**
>
> - **Size does not correct bias** (*Literary Digest*); what counts is the quality of the selection.
> - SRS: margin of error $\approx1/\sqrt n$ (±3 points for 1,000 people), independent of the population size if the population is large.
> - **Stratification**: draw within each group, in proportion; estimator $\sum W_h\bar x_h$, more precise than the SRS when the strata differ.
> - Cluster, quota and convenience designs: less precise, or without a theory of error.
> - An unbalanced sample is corrected by **weighting** ($w=$ population share / sample share), provided people are comparable within the groups.
>
> 📒 **Practice.** Workbook, chapter 3: application 3.6, exercise 3.11.


## 3.7 ➕ Going further: nonparametric methods

> 🧭 **Optional section.** The tests of 3.4 (Student, Welch) assume, at least approximately, that means follow a normal distribution. **Nonparametric** (or *distribution-free*) methods avoid assuming a particular shape. They are valuable for small samples, ordinal variables (ratings from 1 to 5) or very skewed data full of extreme values.

### 3.7.1 Replacing values with their ranks

> 💡 **Intuition.** Instead of working on the values, we **sort** them from smallest to largest and work on their **ranks** (1st, 2nd, 3rd…). An extreme value of 1,000,000 simply has the rank "last": it can no longer distort the result. Ranks lose a little information (the size of the gaps), but gain considerable **robustness**.


For six orders of 12, 15, 14, 10, 13 and 40 dollars, the ranks are 2, 5, 4, 1, 3 and 6: the extreme value (40) simply gets rank 6, the same as it would have had if it were 16.

### 3.7.2 The Mann-Whitney test (two independent groups)

This is the nonparametric counterpart of Welch's test. We pool the two groups, rank all the values, then check whether the ranks of one group are systematically higher than those of the other.

> 💡 **A very telling interpretation.** The statistic $U/(n_1n_2)$ is the probability that an observation drawn at random from group A **exceeds** an observation drawn at random from group B. A value of 0.5: no difference; close to 1: A dominates B. (It is also the **AUC** of volume II.)

**A case where Student's test gets it wrong.** Two small groups of 6 orders: 12, 15, 14, 10, 13 and 40 dollars on one side, 9, 8, 11, 10, 7 and 12 dollars on the other (means of 17.3 and 9.5 dollars). In the first, one customer spends an exceptional amount. Welch's test gives $p=0.15$, Mann-Whitney $p=0.02$.


Almost **all** the customers in the first group spend more than those in the second; the 40 alone inflates the variance and drowns the effect in Student's test ($p\approx0.15$, not significant). The Mann-Whitney test does see the systematic dominance of group A ($p\approx0.02$, significant). This is the power that robustness gains you when data are "dirty".

**On our 400 orders** (shop versus Social), a single `scipy` instruction is enough:


```python
u = stats.mannwhitneyu(shop, social)        # amounts for the two channels (3.4.3)
print(u.statistic, f"{u.pvalue:.1e}")
```
<!--output-->
```text
11246.0 4.4e-09
```

A shop order exceeds a Social order in 71.5% of the pairs compared ($U/(n_1n_2)=11{,}246/(114\times138)=0.715$; $p\approx4\times10^{-9}$). The conclusion is the same as with Welch's test, with a more intuitive interpretation.

### 3.7.3 Other rank tests

| Situation | Parametric test | Nonparametric counterpart |
|---|---|---|
| 2 independent groups | Welch | **Mann-Whitney** (`mannwhitneyu`) |
| 2 paired series | paired Student | **Wilcoxon** signed-rank (`wilcoxon`) |
| $k>2$ groups | ANOVA (`f_oneway`) | **Kruskal-Wallis** (`kruskal`) |
| Correlation | Pearson | **Spearman** / **Kendall** (`spearmanr`, `kendalltau`) |


On our 400 orders, these tests give: Wilcoxon on the 8 parcels of 3.4.3, $p=0.031$; ANOVA on the three channels, $p=3.4\times10^{-7}$, and Kruskal-Wallis, $p=9.4\times10^{-9}$; correlation between delivery time and satisfaction: Pearson $-0.532$, Spearman $-0.511$, Kendall $-0.437$ (p-values that round to 0). For satisfaction (a rating from 1 to 5, hence **ordinal**), Spearman and Kendall are more appropriate than Pearson. In all three cases, the link between delivery time and satisfaction is highly significant.

> ✅ **When should you go nonparametric?** Ordinal data; small samples ($n<20$) that do not look normal; extreme values you do not want to delete. If the data really are normal, Student's test is slightly more powerful (by around 5%): nonparametric methods are a **cheap insurance policy**.

### 3.7.4 Permutation tests: the simplest idea in statistics

> 💡 **Intuition.** $H_0$ says: "the channel has no effect on the amount". If that is true, the "shop" or "Social" label stuck on an order is **arbitrary**: we could have swapped it with any other. So let us **shuffle** the labels at random, recompute the difference of the means, and start again thousands of times. This gives us the **distribution of the difference when $H_0$ is true**, with no assumption about the distribution of the data. The p-value is the frequency of shuffles that give a difference at least as large as the one observed.


On our data, with 20,000 shuffles, not one reaches the observed difference of \$25.8: the largest difference obtained by chance is much smaller. We therefore bound the p-value above by $1/20{,}001\approx5\times10^{-5}$ (the "+1" avoids declaring p = 0). Now let us do the same on the small experiment with 6 + 6 orders, where we can even list all the possible permutations: there are 924 of them, and the exact p-value is 0.0173.


There are $\binom{12}{6}=924$ ways of splitting the 12 values into two groups (a nod to 1.6!); the p-value is the proportion of these 924 splits whose gap between means is at least as large as the one observed. The test is **exact** and needs no assumption. It is very flexible: you can apply it to **any statistic** (median, ratio, correlation), like the bootstrap.

### 3.7.5 Testing for normality

How do you know whether the normality assumption of Student's test is reasonable? Two tools.

**The quantile-quantile plot (QQ plot)**: compare the quantiles of the data with those of a normal distribution; if the points follow the line, the data are normal. **The Shapiro-Wilk test**: $H_0$ = "the data are normal". On our amounts, it clearly rejects normality ($p=3\times10^{-18}$); on their logarithm, it does not reject ($p=0.846$, and the Kolmogorov-Smirnov test gives $p=0.879$, a slightly optimistic value because the mean and standard deviation were estimated from the same data).


The raw amount is **clearly not normal** ($p\approx10^{-18}$), whereas its logarithm is perfectly compatible with normality (no rejection: $p\approx0.85$), which confirms the **log-normal** structure seen in 3.1.5. The **Kolmogorov-Smirnov test** compares the observed cumulative distribution function with that of a given distribution (or two samples with each other).

> ⚠️ **Pitfall: testing for normality is not always useful.** With a lot of data, these tests reject normality for tiny deviations of no consequence; with little data, they detect nothing. Rely above all on **charts** and on the **CLT**: the normality of the **mean** (which is what matters for Student) is guaranteed as soon as $n$ is large, even if the data are not normal.

> ✅ **Key takeaways (nonparametric).**
>
> - Working on **ranks** makes a method robust to extreme values and applicable to ordinal data.
> - **Mann-Whitney** (2 groups), **Wilcoxon** (paired), **Kruskal-Wallis** ($k$ groups), **Spearman/Kendall** (correlation).
> - **Permutation test**: shuffle the labels to build the distribution of the statistic under $H_0$; valid for any statistic.
> - **Shapiro-Wilk** and **Kolmogorov-Smirnov** test a distribution, but prefer charts and the CLT.
>
> 📒 **Practice.** Workbook, chapter 3: application 3.7, exercise 3.12.


## Chapter 3 summary

You can now:

- **describe** a dataset (location, spread, shape, relationships) and **always draw before calculating**;
- **estimate** a parameter (moments, maximum likelihood), judge an estimator by its bias and variance, and explain why we divide by $n-1$;
- **quantify uncertainty** with confidence intervals (Student, Wilson, bootstrap), without misreading them;
- **test** a hypothesis (Student, Welch, proportions, A/B, chi-squared) while distinguishing significance from practical importance;
- **size** an experiment (power), and **avoid false positives** (multiple testing, *peeking*);
- (optionally) **sample** properly and use **distribution-free** methods.

Chapter 4 changes register: after the theory, **hands-on code**. Python, R, algorithms, NumPy, pandas, visualization: these are the tools that will let you apply everything you have just learned to real data.

> 📒 **Practice.** The volume I workbook (chapter 3) gathers seven guided applications on the dataset of 400 orders and twelve solved exercises, from hand calculation to synthesis.
