## 2.3 Expected value, variance, covariance

A complete distribution (a curve, a table) is rich but cumbersome. In practice, we sum it up in **a few numbers**: where is its center? How far does it spread? How do two variables move together? This section defines these three summaries, proves their properties and applies them to decisions with real figures.

### 2.3.1 The expected value: the "long-run" average

> 💡 **Intuition.** The **expected value** $E[X]$ is the average value $X$ would take if the experiment were repeated a very large number of times. It is a **weighted average**: each value counts in proportion to its probability.

For a discrete variable and for a continuous variable (with density $f$):

$$E[X]=\sum_k k\,P(X=k)\qquad\text{and}\qquad E[X]=\int_{-\infty}^{+\infty}x\,f(x)\,dx.$$

**Example 1: the die.** $E[X]=1\cdot\tfrac16+2\cdot\tfrac16+\dots+6\cdot\tfrac16=\tfrac{21}6=3.5$. Notice that the expected value is **not** a possible value: you will never roll a 3.5. It is a center of gravity, not a result.

**Example 2: a decision.** The owner is wondering whether to launch a new lamp. She considers three scenarios for the profit of the first quarter:

| Scenario | Probability | Profit (\$) |
|---|---:|---:|
| Big success | 0.3 | +5,000 |
| Moderate success | 0.5 | +1,000 |
| Failure | 0.2 | −3,000 |

$$E[X]=0.3\times5000+0.5\times1000+0.2\times(-3000)=1500+500-600=1400.$$

The launch earns **on average** \$1,400. A safe alternative would earn \$1,200. Should she launch? The expected value alone says yes, but it says nothing about the **risk**: there is a 20% chance of losing money. That is exactly the role of the variance, below.

#### Properties of the expected value

> 📐 **Linearity.** For any variables $X$, $Y$ and constants $a$, $b$:
>
> $$E[aX+b]=aE[X]+b,\qquad E[X+Y]=E[X]+E[Y].$$
>
> *Proof of the first (discrete case).* $E[aX+b]=\sum_k(ak+b)P(X=k)=a\sum_k kP(X=k)+b\sum_kP(X=k)=aE[X]+b\cdot1$. $\blacksquare$
>
> The second is proved in the same way with a double sum. It is **always true, even if $X$ and $Y$ are dependent**: that is what makes it so powerful.

**Example of use.** If daily sales have an expected value of 120 items at \$25 each, the revenue $25X$ has expected value $25\times120=3{,}000$ dollars: we simply multiply.

**An elegant application: the expected value of a binomial.** A binomial $X\sim\text{Bin}(n,p)$ is the sum of $n$ Bernoulli variables: $X=B_1+\dots+B_n$, with $E[B_i]=1\cdot p+0\cdot(1-p)=p$. By linearity,

$$E[X]=E[B_1]+\dots+E[B_n]=np.$$

Without a single calculation involving $\binom nk$! For our 20 visitors at 20%: $E[X]=4$, as we had guessed.

| Distribution | Expected value |
|---|---|
| Bernoulli$(p)$ | $p$ |
| Binomial$(n,p)$ | $np$ |
| Poisson$(\lambda)$ | $\lambda$ |
| Exponential$(\lambda)$ | $1/\lambda$ |
| Uniform$(a,b)$ | $(a+b)/2$ |
| Normal$(\mu,\sigma^2)$ | $\mu$ |

> ⚠️ **Careful: $E[XY]\neq E[X]E[Y]$ in general**, and $E[f(X)]\neq f(E[X])$ in general. Example: for the die, $E[X^2]=\tfrac{91}6\approx15.17$, whereas $(E[X])^2=12.25$. The gap between these two numbers is precisely the **variance**.

### 2.3.2 The variance: measuring spread

Two shopkeepers each make an average profit of \$1,000 a month. For one, it is always between 950 and 1,050. For the other, it swings from −2,000 to +4,000. Same expected value, very different risks. The **variance** measures the typical distance from the center:

$$\operatorname{Var}(X)=E\bigl[(X-\mu)^2\bigr],\qquad \mu=E[X].$$

We take the **square** of the deviation so that positive and negative deviations do not cancel out. The **standard deviation** $\sigma=\sqrt{\operatorname{Var}(X)}$ brings the result back to the original unit (dollars, not dollars²).

> 📐 **Computing formula ("mean of the squares minus square of the mean").**
>
> $$\operatorname{Var}(X)=E[X^2]-\bigl(E[X]\bigr)^2.$$
>
> *Proof.* Expand the square: $(X-\mu)^2=X^2-2\mu X+\mu^2$. By linearity, $E[(X-\mu)^2]=E[X^2]-2\mu E[X]+\mu^2=E[X^2]-2\mu^2+\mu^2=E[X^2]-\mu^2$. $\blacksquare$

*(Reminder from the ➕ section on numerical analysis: this formula is perfect on paper, but dangerous on a computer if $\mu$ is large compared with $\sigma$.)*

**Back to the lamp.** Let us compute $E[X^2]$, then the variance:

$$E[X^2]=0.3\times5000^2+0.5\times1000^2+0.2\times3000^2=7.5\cdot10^6+0.5\cdot10^6+1.8\cdot10^6=9.8\cdot10^6,$$

$$\operatorname{Var}(X)=9.8\cdot10^6-1400^2=9.8\cdot10^6-1.96\cdot10^6=7.84\cdot10^6,\qquad\sigma=2800\ \text{dollars}.$$

The standard deviation (\$2,800) is **twice as large** as the expected value (\$1,400): this option is very risky. Compared with the safe option at \$1,200, the average gain is only \$200 higher while the risk is considerable. Many people (and many shop owners) would prefer the safe option. There is no mathematically "right" answer: the variance **quantifies** the risk so that the decision is an informed one.

#### Properties of the variance

> 📐 **Effect of a change of scale.** $\operatorname{Var}(aX+b)=a^2\operatorname{Var}(X)$.
>
> *Proof.* $E[aX+b]=a\mu+b$, so $(aX+b)-E[aX+b]=a(X-\mu)$ and $\operatorname{Var}(aX+b)=E[a^2(X-\mu)^2]=a^2\operatorname{Var}(X)$. $\blacksquare$
>
> Consequences: adding a constant ($+b$) does not change the spread; multiplying by $a$ multiplies the standard deviation by $|a|$. Converting dollars into another currency multiplies the standard deviation by the exchange rate, and that is all.

> 📐 **Sum of independent variables.** If $X$ and $Y$ are **independent**, $\operatorname{Var}(X+Y)=\operatorname{Var}(X)+\operatorname{Var}(Y)$. (We prove the general case in 2.3.3.)

**Variance of a binomial.** For a Bernoulli $B_i$: $E[B_i^2]=p$ (because $B_i^2=B_i$), so $\operatorname{Var}(B_i)=p-p^2=p(1-p)$. For $X=\sum B_i$ with independent $B_i$: $\operatorname{Var}(X)=np(1-p)$.

| Distribution | Variance |
|---|---|
| Bernoulli$(p)$ | $p(1-p)$ |
| Binomial$(n,p)$ | $np(1-p)$ |
| Poisson$(\lambda)$ | $\lambda$ (variance = expected value!) |
| Exponential$(\lambda)$ | $1/\lambda^2$ |
| Uniform$(a,b)$ | $(b-a)^2/12$ |
| Normal$(\mu,\sigma^2)$ | $\sigma^2$ |

A simulation of 200,000 draws from four of these distributions (binomial, Poisson, exponential and normal) recovers the values in these two tables to within 1% (for example, 4.004 for the expected value of a binomial$(20,\,0.2)$ against 4 in theory, and 3.209 for its variance against 3.2).

The **Poisson distribution** has the special property that its variance equals its expected value. If the owner's orders vary *much more* than their mean (this is called **overdispersion**), it is a sign that the Poisson model is too simple.

### 2.3.3 Covariance and correlation: moving together

> 💡 **Intuition.** On days when the owner spends more on advertising, does she sell more? We want to measure whether two variables **vary in the same direction**. Each day, we look at whether $X$ is above its mean and whether $Y$ is too: if the two deviations have **the same sign** most of the time, the covariance is positive.

$$\operatorname{Cov}(X,Y)=E\bigl[(X-\mu_X)(Y-\mu_Y)\bigr]=E[XY]-E[X]E[Y].$$

**Worked by hand.** Four weeks: advertising spend $x=(10,20,30,40)$ in dollars and sales $y=(12,18,26,32)$.

- Means: $\bar x=25$, $\bar y=22$.
- Deviations from the mean: $x-\bar x=(-15,-5,5,15)$ and $y-\bar y=(-10,-4,4,10)$.
- Products: $(150,\ 20,\ 20,\ 150)$, which add up to 340, so the covariance is $340/4=85$.

A programming pitfall lurks here: libraries do not all divide by the same number.

```python
import numpy as np
x = np.array([10, 20, 30, 40.0]); y = np.array([12, 18, 26, 32.0])
print("by hand (÷ n)   :", ((x - x.mean()) * (y - y.mean())).mean())
print("np.cov  (÷ n-1) :", np.cov(x, y)[0, 1].round(2))
```
<!--output-->
```text
by hand (÷ n)   : 85.0
np.cov  (÷ n-1) : 113.33
```

> ⚠️ **$n$ or $n-1$?** `np.cov` divides by $n-1$ (unbiased estimator, section 3.2) and gives 113.33; the formula for the **distribution** divides by $n$. For large samples the difference disappears; here, with $n=4$, it is visible. We will come back to this.

**The problem: covariance depends on the units.** If we measure the spending in cents, the covariance is multiplied by 100 even though the relationship has not changed! We **normalize** by dividing by the standard deviations, which gives Pearson's **correlation**:

$$\rho_{XY}=\frac{\operatorname{Cov}(X,Y)}{\sigma_X\,\sigma_Y}\in[-1,\ 1].$$

> 📐 **Why $\rho$ is always between −1 and 1.** This is exactly the Cauchy-Schwarz inequality from chapter 1! Put the deviations from the mean $(x_i-\bar x)$ in a vector $\mathbf{u}$ and $(y_i-\bar y)$ in $\mathbf{v}$. Then $\operatorname{Cov}\propto\mathbf{u}\cdot\mathbf{v}$, $\sigma_X\propto\lVert\mathbf{u}\rVert$, $\sigma_Y\propto\lVert\mathbf{v}\rVert$ (the factors of $1/n$ cancel out in the ratio), and
>
> $$\rho=\frac{\mathbf{u}\cdot\mathbf{v}}{\lVert\mathbf{u}\rVert\,\lVert\mathbf{v}\rVert}=\cos\theta\in[-1,1].$$
>
> **Correlation is the cosine of the angle between the two vectors of deviations.** $\rho=1$: same direction; $\rho=-1$: opposite directions; $\rho=0$: perpendicular (orthogonal) vectors. $\blacksquare$

Here, $\rho=\dfrac{85}{\sqrt{125\times58}}\approx0.998$, an almost perfectly linear relationship.

![Four scatter plots and their correlations. The last one shows that zero correlation does not imply independence.](figures/ch02-correlations.png)

> ⚠️ **Three essential warnings.**
>
> 1. **Correlation is not causation.** Ice cream sales and sunburns are correlated; neither causes the other: the heat explains both. (Volume II has an optional chapter on this, causal inference.)
> 2. **Independent ⇒ uncorrelated, but not the other way around.** The last scatter plot in the figure is a parabola: $Y$ is a **function** of $X$ (give or take a little noise), so it is strongly dependent, and yet $\rho\approx0$. This happens because $\rho$ only detects **linear** relationships.
> 3. **Always look at the scatter plot.** A single number can hide a very different structure (we will show it with the "quartet" in section 3.1).

> 📐 **Variance of a sum (general case).** $\operatorname{Var}(X+Y)=\operatorname{Var}(X)+\operatorname{Var}(Y)+2\operatorname{Cov}(X,Y)$.
>
> *Proof.* Let $\tilde X=X-\mu_X$ and $\tilde Y=Y-\mu_Y$. Then $\operatorname{Var}(X+Y)=E[(\tilde X+\tilde Y)^2]=E[\tilde X^2]+2E[\tilde X\tilde Y]+E[\tilde Y^2]$, which is indeed $\operatorname{Var}X+2\operatorname{Cov}(X,Y)+\operatorname{Var}Y$. $\blacksquare$
>
> If $X$ and $Y$ are independent, $\operatorname{Cov}=0$ and we recover the additivity of variances.

**Example: diversification.** The daily sales of two products, $X$ and $Y$, each have a mean of 50 and a standard deviation of 10. How variable are the **total** sales $X+Y$?

- If the two products are **positively correlated** ($\rho=+0.5$): $\operatorname{Var}=100+100+2\times0.5\times100=300$, so $\sigma\approx17.3$.
- If the two products are **negatively correlated** ($\rho=-0.5$: when one sells badly, the other sells well): $\operatorname{Var}=100+100-100=100$, so $\sigma=10$.

Same means, same individual standard deviations, but a total that is **much less variable** (a standard deviation of 10 instead of 17) when the products offset each other. This is the principle of **diversification**: we combine products (or investments) whose ups and downs do not coincide, to stabilize the whole. A simulation of 100,000 days confirms these two values (17.29 and 9.97).

#### The covariance matrix

With several variables, we put all the variances and covariances in a **covariance matrix** $\boldsymbol\Sigma$: variances on the diagonal, covariances elsewhere. It is **symmetric** and its eigenvalues are **never negative**; it is the matrix whose eigenvectors we computed in 1.1.3 (a preview of PCA).

The **correlation** matrix is its "normalized" version: 1s on the diagonal and everything between −1 and 1. Take three variables measured over 365 days: temperature, number of visits and sales. We get correlations of 0.76 between temperature and visits, 0.84 between visits and sales, and 0.67 between temperature and sales. The temperature-sales correlation, a little weaker, is an **indirect** effect: temperature acts on visits, which act on sales.

> ✅ **Key takeaways (expected value, variance, covariance).**
>
> - $E[X]$ = weighted long-run average; **linear**: $E[aX+b]=aE[X]+b$, and $E[X+Y]=E[X]+E[Y]$ always.
> - $\operatorname{Var}(X)=E[(X-\mu)^2]=E[X^2]-\mu^2$; $\sigma=\sqrt{\operatorname{Var}}$; $\operatorname{Var}(aX+b)=a^2\operatorname{Var}(X)$.
> - $\operatorname{Var}(X+Y)=\operatorname{Var}X+\operatorname{Var}Y+2\operatorname{Cov}(X,Y)$: the covariance measures how the variables combine.
> - $\rho=\operatorname{Cov}/(\sigma_X\sigma_Y)$ is a **cosine**: between −1 and 1, with no unit. It measures only the **linear** link, and never proves causation.
> - The covariance matrix holds all the covariances; it is the central object of PCA.

> 📒 **Practice.** Workbook, chapter 2: application 2.5 (diversification and covariance matrix), exercises 2.7 and 2.8.

```python hide
# Checks every number quoted in section 2.3.
import numpy as np
from scipy import stats
profits = np.array([5000, 1000, -3000]); probs = np.array([0.3, 0.5, 0.2])
e = (profits * probs).sum(); e2 = (profits**2 * probs).sum()
print("lamp: E =", e, "| E[X^2] =", e2, "| Var =", e2 - e**2, "| sigma =", np.sqrt(e2 - e**2), "| P(loss) =", probs[profits < 0].sum())
die = np.arange(1, 7); print("die: E =", die.mean(), "| E[X^2] =", round((die**2).mean(), 2), "| E^2 =", die.mean()**2)
rng = np.random.default_rng(21)
distributions = {"Binomial(20, 0.2)": (stats.binom(20, 0.2), rng.binomial(20, 0.2, 200_000)),
        "Poisson(3)": (stats.poisson(3), rng.poisson(3, 200_000)),
        "Exponential(0.5)": (stats.expon(scale=2), rng.exponential(2, 200_000)),
        "Normal(120, 15)": (stats.norm(120, 15), rng.normal(120, 15, 200_000))}
for name, (dist, sample) in distributions.items():
    print(f"{name:<20} E {dist.mean():.3f} vs {sample.mean():.3f} | Var {dist.var():.3f} vs {sample.var():.3f}")
x = np.array([10, 20, 30, 40.0]); y = np.array([12, 18, 26, 32.0])
print("cov =", ((x - x.mean()) * (y - y.mean())).mean(), "| np.cov =", np.cov(x, y)[0, 1].round(2), "| rho =", np.corrcoef(x, y)[0, 1].round(4), "| 85/sqrt(125*58) =", round(85 / np.sqrt(125 * 58), 4))
rng = np.random.default_rng(8)
for rho in (0.5, -0.5):
    cov = [[100, rho * 100], [rho * 100, 100]]
    total = rng.multivariate_normal([50, 50], cov, size=100_000).sum(axis=1)
    print(f"diversification rho={rho:+.1f}: simulated sigma {total.std():.2f} | theory {np.sqrt(200 + 2 * rho * 100):.2f}")
rng = np.random.default_rng(2)
n = 365
temperature = rng.normal(25, 6, n); visits = 80 + 3 * temperature + rng.normal(0, 15, n); sales = 0.2 * visits + rng.normal(0, 3, n)
print("correlations temperature-visits, visits-sales, temperature-sales:", np.corrcoef(np.column_stack([temperature, visits, sales]).T).round(2)[[0, 1, 0], [1, 2, 2]])
```
<!--output-->
```text
lamp: E = 1400.0 | E[X^2] = 9800000.0 | Var = 7840000.0 | sigma = 2800.0 | P(loss) = 0.2
die: E = 3.5 | E[X^2] = 15.17 | E^2 = 12.25
Binomial(20, 0.2)    E 4.000 vs 4.004 | Var 3.200 vs 3.209
Poisson(3)           E 3.000 vs 3.005 | Var 3.000 vs 3.006
Exponential(0.5)     E 2.000 vs 2.001 | Var 4.000 vs 3.968
Normal(120, 15)      E 120.000 vs 120.001 | Var 225.000 vs 225.467
cov = 85.0 | np.cov = 113.33 | rho = 0.9983 | 85/sqrt(125*58) = 0.9983
diversification rho=+0.5: simulated sigma 17.29 | theory 17.32
diversification rho=-0.5: simulated sigma 9.97 | theory 10.00
correlations temperature-visits, visits-sales, temperature-sales: [0.76 0.84 0.67]
```
