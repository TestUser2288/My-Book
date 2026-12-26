## 2.1 The GLM framework

> 💡 **Intuition.** A linear regression says: "*the mean of $Y$ is a linear combination of the explanatory variables, and around that mean, $Y$ fluctuates like a normal distribution*". A GLM relaxes both halves of this sentence: the distribution around the mean can be **Bernoulli, Poisson, Gamma…**; and it is a **transformation** of the mean (the *link*) that is a linear combination. Everything else (estimation, tests, diagnostics) is the same machinery as for the least squares line, applied with **weights** that change at each iteration.

### 2.1.1 Why the line is no longer enough

Let us first look at our three response variables, without modeling anything.

```python hide
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

customers = pd.read_csv("data/customers.csv")
print(customers[["age", "acquisition_channel", "welcome_offer", "repurchase_12m", "orders_per_year", "annual_spend"]].head(6).to_string())
print()
n = customers["orders_per_year"]
d = customers["annual_spend"]
print("repurchase_12m : values", sorted(customers["repurchase_12m"].unique().tolist()), "| proportion of 1s:", round(customers["repurchase_12m"].mean(), 3))
print("orders_per_year: mean", round(n.mean(), 2), "| variance", round(n.var(), 2), "| share of zeros", round((n == 0).mean(), 3))
print("annual_spend   : mean", round(d.mean(), 1), "| median", round(d.median(), 1), "| standard deviation", round(d.std(), 1),
      "| share of zeros", round((d == 0).mean(), 3))
```
<!--output-->
```text
   age acquisition_channel  welcome_offer  repurchase_12m  orders_per_year  annual_spend
0   19              Social              0               0                4        116.50
1   43             Website              1               1                2        148.92
2   35                Shop              1               0                6        509.05
3   42              Social              0               0                0          0.00
4   21              Social              0               0                7        321.77
5   30             Website              0               1               13       1141.53

repurchase_12m : values [0, 1] | proportion of 1s: 0.509
orders_per_year: mean 3.88 | variance 13.27 | share of zeros 0.13
annual_spend   : mean 247.0 | median 156.5 | standard deviation 297.2 | share of zeros 0.13
```

Three variables, three natures. `repurchase_12m` takes only the values 0 and 1 (51% of customers bought again). `orders_per_year` is a count: 3.88 orders on average, but with a variance of 13.27, that is, **3.4 times the mean** (we will come back to this), and 13% of customers at zero. `annual_spend` is an amount: a mean of \$247 but a median of \$156.5 and a standard deviation of \$297 (larger than the mean): the signature of strong right skew, again with 13% of zeros (they are the same customers: no order, no spend).

**First problem: probabilities leave $[0,1]$.** To explain `repurchase_12m` (0 or 1) with a line, we fit what is called a **linear probability model**: $P(Y=1)=\beta_0+\beta_1x_1+\dots$, estimated by ordinary least squares. Let us use the customers who answered the satisfaction survey (section 2.2): for them we have two average ratings, `product_score` (questions 1 to 4) and `service_score` (questions 5 to 8). We fit the same model in two ways: by least squares (the **linear probability model**) and by a GLM with a Bernoulli distribution and a logit link.

```python hide
survey = pd.read_csv("data/satisfaction_survey.csv")
survey["product_score"] = survey[["q1", "q2", "q3", "q4"]].mean(axis=1)
survey["service_score"] = survey[["q5", "q6", "q7", "q8"]].mean(axis=1)
respondents = customers.merge(survey[["customer_id", "product_score", "service_score"]], on="customer_id")
print("respondents:", len(respondents))
```
<!--output-->
```text
respondents: 1212
```

```python
formula = "repurchase_12m ~ product_score + service_score + welcome_offer + age"
linear = smf.ols(formula, respondents).fit()
logistic = smf.glm(formula, respondents, family=sm.families.Binomial()).fit()
```

```python hide
p_lin = linear.fittedvalues
print("probabilities \"predicted\" by the line: min", round(p_lin.min(), 3), "| max", round(p_lin.max(), 3))
print("number of customers with a probability < 0:", int((p_lin < 0).sum()), "| > 1:", int((p_lin > 1).sum()))

# A "dream" customer: perfect ratings, offer received, 20 years old
dream = pd.DataFrame({"product_score": [5.0], "service_score": [5.0], "welcome_offer": [1], "age": [20]})
print("dream customer: line =", round(float(linear.predict(dream).iloc[0]), 3), "| logistic regression =", round(float(logistic.predict(dream).iloc[0]), 3))
# A "nightmare" customer
nightmare = pd.DataFrame({"product_score": [1.0], "service_score": [1.0], "welcome_offer": [0], "age": [65]})
print("nightmare customer: line =", round(float(linear.predict(nightmare).iloc[0]), 3), "| logistic regression =", round(float(logistic.predict(nightmare).iloc[0]), 3))
```
<!--output-->
```text
probabilities "predicted" by the line: min -0.071 | max 0.95
number of customers with a probability < 0: 3 | > 1: 0
dream customer: line = 1.005 | logistic regression = 0.905
nightmare customer: line = -0.355 | logistic regression = 0.021
```

Let us be precise about what these two fits show. On our 1,212 respondents, the line predicts probabilities between $-0.071$ and $0.95$: only **3 customers** receive a negative "probability", and none exceeds 1. The drawback therefore remains modest *as long as we stay in the middle of the data* (which is why some practitioners, notably in economics, do use this approach at times). But as soon as we approach the extremes, the flaw in principle appears: for the "dream" customer (perfect ratings, offer received, 20 years old), the line announces **1.005**, a probability above 1; for the "nightmare" customer, it announces **$-0.355$**, a negative probability. Logistic regression answers 0.905 and 0.021: plausible values, never outside $[0,1]$. There is a second, quieter flaw: the variance of a 0/1 is $p(1-p)$, it **depends on the mean**, so the standard errors of the line are wrong.

**Second problem: the spread is not constant.** For a count, the larger the mean, the more the values spread out (think of a customer who orders once a year on average: they order 0, 1 or 2 times; a customer who orders 20 times on average: between 10 and 30). Linear regression assumes a **constant** variance (homoscedasticity). For a yes/no, the variance is $p(1-p)$: it too depends on the mean $p$. Let us look at the order counts, by channel.

```python hide
by_channel = customers.groupby("acquisition_channel")["orders_per_year"].agg(mean="mean", variance="var", customers="count")
by_channel["variance / mean"] = by_channel["variance"] / by_channel["mean"]
print(by_channel.round(2).to_string())

# Observed frequencies and frequencies of a Poisson distribution with the same mean
from scipy import stats
lam = n.mean()
values = np.arange(0, 11)
obs = np.array([(n == k).mean() for k in values])
poi = stats.poisson.pmf(values, lam)
tab = pd.DataFrame({"observed": obs, "Poisson(%.2f)" % lam: poi}, index=values)
tab.loc["11 or +"] = [(n >= 11).mean(), stats.poisson.sf(10, lam)]
print()
print(tab.round(3).to_string())
```
<!--output-->
```text
                     mean  variance  customers  variance / mean
acquisition_channel                                            
Shop                 4.14     13.75        504             3.32
Social               3.46     11.84        816             3.42
Website              4.20     14.32        680             3.41

         observed  Poisson(3.88)
0           0.130          0.021
1           0.154          0.080
2           0.158          0.155
3           0.130          0.201
4           0.096          0.195
5           0.088          0.151
6           0.060          0.098
7           0.048          0.054
8           0.038          0.026
9           0.020          0.011
10          0.018          0.004
11 or +     0.060          0.002
```

The variance of the counts is **3.3 to 3.4 times their mean in each of the three channels**. Yet a Poisson distribution requires variance $=$ mean. Comparing the observed frequencies with those of a Poisson distribution with the same mean shows it unambiguously: a Poisson distribution with mean 3.88 would predict 2.1% of customers with zero orders, whereas we observe 13.0%; it would predict 0.2% of customers with 11 orders or more, whereas we observe 6.0%. The observed distribution is **flatter** than Poisson, with too many values at *each* end: this is **overdispersion**. We will deal with it in section 2.3.

**Third problem: positive, skewed amounts, with zeros.** An annual spend cannot be negative, its spread increases with its level (big customers vary by many more dollars than small ones) and there is a clump of customers at zero. A normal distribution is not suitable at all. Let us sum all this up in one figure.

```python hide
fig, axes = plt.subplots(1, 3, figsize=(13, 3.9))
BLUE, ORANGE, AQUA, RED = "#2a78d6", "#eb6834", "#1baf7a", "#e34948"

# (a) predicted probabilities: line (horizontal axis) versus logistic (vertical axis), for each respondent
ax = axes[0]
ax.axvspan(-0.5, 0, color=RED, alpha=0.10, lw=0); ax.axvspan(1, 1.1, color=RED, alpha=0.10, lw=0)
ax.scatter(linear.fittedvalues, logistic.fittedvalues, s=5, color="#898781", alpha=0.5)
x_dream = float(linear.predict(dream).iloc[0]); y_dream = float(logistic.predict(dream).iloc[0])
x_night = float(linear.predict(nightmare).iloc[0]); y_night = float(logistic.predict(nightmare).iloc[0])
ax.scatter([x_dream, x_night], [y_dream, y_night], s=50, color=ORANGE, zorder=3)
ax.annotate("dream customer", (x_dream, y_dream), (0.45, 0.99), fontsize=8, color=ORANGE, arrowprops=dict(arrowstyle="-", color=ORANGE, lw=0.8))
ax.annotate("nightmare customer", (x_night, y_night), (-0.42, 0.20), fontsize=8, color=ORANGE, arrowprops=dict(arrowstyle="-", color=ORANGE, lw=0.8))
ax.plot([0, 1], [0, 1], color=BLUE, lw=1, ls=":")
ax.set_xlim(-0.45, 1.1); ax.set_ylim(0, 1.05)
ax.set_xlabel("probability predicted by the line (OLS)"); ax.set_ylabel("probability predicted by the logistic model")
ax.set_title("(a) a yes/no: the line can leave [0, 1]")

# (b) counts: observed versus Poisson
ax = axes[1]
x = np.arange(0, 13)
ax.bar(x - 0.2, [(n == k).mean() for k in x], width=0.4, color=BLUE, label="observed")
ax.bar(x + 0.2, stats.poisson.pmf(x, lam), width=0.4, color=ORANGE, label="Poisson with the same mean")
ax.set_xlabel("number of orders in the year"); ax.set_ylabel("proportion of customers")
ax.set_title("(b) a count: too dispersed for Poisson"); ax.legend(frameon=False, fontsize=8)

# (c) annual spend
ax = axes[2]
ax.hist(d, bins=np.arange(0, 1300, 40), color=AQUA)
ax.set_xlabel("annual spend ($)"); ax.set_ylabel("number of customers")
ax.set_title("(c) an amount: positive, skewed, zeros")
plt.tight_layout()
plt.savefig("figures/ch02-why-glm.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Three variables, three problems for the least squares line. (a) Probability of buying again predicted by the line (horizontal axis) and by the logistic model (vertical axis) for each of the 1,212 respondents: the red areas are impossible values for a probability; the two orange points are extreme profiles, for which the line leaves [0, 1] while the logistic model stays reasonable. (b) Number of orders: the Poisson distribution with the same mean is too narrow. (c) Annual spend: right skew and a peak at zero.](figures/ch02-why-glm.png)

Let us read the three panels. In (a), each point is a respondent: if the two models agreed everywhere, the points would follow the dotted diagonal. This is almost the case in the middle of the cloud (between 0.2 and 0.8), but the logistic model curves at the ends to stay in $[0,1]$, while the line goes straight on: the two orange points have fallen into the red areas (impossible values). In (b), the observed distribution is much more spread out than the Poisson. In (c), spend is positive and very skewed; the peak in the first bin contains, among others, the 13% of customers at zero. **Each of these three problems has its solution in the GLM framework**: the logistic model (section 2.2), Poisson and its negative binomial variant (2.3), the Gamma distribution for positive amounts (2.3) and the Tweedie distribution for amounts with zeros (2.6).

### 2.1.2 The three ingredients of a GLM

A generalized linear model is defined by **three ingredients**.

1. **A random component.** The observations $Y_1,\dots,Y_n$ are **independent**, and each $Y_i$ follows a distribution from the same *exponential family* (see 2.1.3), with mean $\mu_i=E[Y_i]$. Examples: normal, Bernoulli, binomial, Poisson, Gamma.
2. **A linear predictor.** For customer $i$ with explanatory variables $x_i=(1,x_{i1},\dots,x_{ip})$,
$$\eta_i=x_i^\top\beta=\beta_0+\beta_1x_{i1}+\dots+\beta_px_{ip}.$$
3. **A link function** $g$, monotonic and differentiable, which connects the mean to the predictor:
$$g(\mu_i)=\eta_i\qquad\Longleftrightarrow\qquad \mu_i=g^{-1}(\eta_i).$$

The linear regression of chapter 1 is the case where the distribution is **normal** and the link is the **identity** ($g(\mu)=\mu$).

> 💡 **Where did the error $\varepsilon$ go?** Linear regression is often written $Y=x^\top\beta+\varepsilon$. In a GLM, we can no longer "add an error": you cannot add symmetric noise to a 0/1. Instead, we describe the **conditional distribution** of $Y$ given $x$ (its mean, through the link, and its shape, through the family). This change of viewpoint will be very useful in chapter 6.

### 2.1.3 The exponential family

The distributions we care about all have the **same form**. We say that a distribution belongs to the *exponential dispersion family* if its density (or mass function) can be written
$$f(y;\theta,\phi)=\exp\Big\{\frac{y\,\theta-b(\theta)}{\phi}+c(y,\phi)\Big\},$$
where $\theta$ is the **natural parameter** (it carries the mean), $\phi>0$ the **dispersion parameter**, $b$ a twice differentiable function, and $c$ a function that does not depend on $\theta$. The remarkable point is that $b$ **alone determines** the mean and the variance.

> 📐 **Proposition.** $E[Y]=b'(\theta)$ and $\mathrm{Var}(Y)=\phi\,b''(\theta)$.
>
> *Proof.* Let $\ell(\theta)=\log f(y;\theta,\phi)=\dfrac{y\theta-b(\theta)}{\phi}+c(y,\phi)$. Its derivative (the **score**) is $U=\dfrac{\partial\ell}{\partial\theta}=\dfrac{y-b'(\theta)}{\phi}$. Two classical properties of the likelihood (Volume I, section 3.2.5, gives the context) are all we need. *(i)* $E[U]=0$: indeed $\int f\,dy=1$ for every $\theta$, and differentiating under the integral, $0=\int\frac{\partial f}{\partial\theta}dy=\int\frac{\partial\log f}{\partial\theta}\,f\,dy=E[U]$. So $E[Y]=b'(\theta)$. *(ii)* $E[U^2]=-E\big[\frac{\partial^2\ell}{\partial\theta^2}\big]$: differentiate the previous identity a second time. Here $\frac{\partial^2\ell}{\partial\theta^2}=-\frac{b''(\theta)}{\phi}$ does not depend on $y$, and $E[U^2]=\dfrac{\mathrm{Var}(Y)}{\phi^2}$. The equality becomes $\dfrac{\mathrm{Var}(Y)}{\phi^2}=\dfrac{b''(\theta)}{\phi}$, that is, $\mathrm{Var}(Y)=\phi\,b''(\theta)$. $\square$

Since $\mu=b'(\theta)$, we can express $b''(\theta)$ as a function of $\mu$: it is called the **variance function** $V(\mu)$, and we obtain the fundamental relation
$$\boxed{\mathrm{Var}(Y)=\phi\,V(\mu).}$$
The chosen family therefore dictates **how the variance depends on the mean**. Here are the four cases of the chapter, in their canonical form (you can check each row by expanding the density).

| Distribution | $\theta$ | $b(\theta)$ | $\phi$ | $V(\mu)$ | Canonical link |
|---|---|---|---|---|---|
| Normal$(\mu,\sigma^2)$ | $\mu$ | $\theta^2/2$ | $\sigma^2$ | $1$ | identity |
| Bernoulli$(p)$ | $\log\frac{p}{1-p}$ | $\log(1+e^\theta)$ | $1$ | $\mu(1-\mu)$ | logit |
| Poisson$(\lambda)$ | $\log\lambda$ | $e^\theta$ | $1$ | $\mu$ | log |
| Gamma (mean $\mu$, shape $\nu$) | $-1/\mu$ | $-\log(-\theta)$ | $1/\nu$ | $\mu^2$ | inverse |

Take the Poisson distribution by hand: $f(y;\lambda)=e^{-\lambda}\lambda^y/y!=\exp\{y\log\lambda-\lambda-\log y!\}$. We read off $\theta=\log\lambda$, $b(\theta)=e^\theta$ (since $\lambda=e^\theta$), $\phi=1$ and $c(y)=-\log y!$. Then $b'(\theta)=e^\theta=\lambda$ and $b''(\theta)=e^\theta=\lambda$: the mean **and** the variance equal $\lambda$, as we have known since Volume I.

A numerical check (workbook, application 2.1) confirms the four rows of the table: we differentiate $b$ numerically, and compare $b'(\theta)$ and $\phi\,b''(\theta)$ with the mean and variance of a sample of 400,000 simulated draws.

```python hide-code
rng = np.random.default_rng(21)

def d1(f, x):
    h = 1e-4 * abs(x)          # relative step: theta ranges from 1/60 to 5 depending on the distribution
    return (f(x + h) - f(x - h)) / (2 * h)

def d2(f, x):
    h = 1e-4 * abs(x)
    return (f(x + h) - 2 * f(x) + f(x - h)) / h**2

N = 400_000
cases = [
    # name, theta, b, phi, simulated sample
    ("Normal(5, sigma²=4)", 5.0, lambda t: t**2 / 2, 4.0, rng.normal(5, 2, N)),
    ("Bernoulli(0.3)", np.log(0.3 / 0.7), lambda t: np.log1p(np.exp(t)), 1.0, rng.binomial(1, 0.3, N)),
    ("Poisson(3)", np.log(3.0), lambda t: np.exp(t), 1.0, rng.poisson(3, N)),
    ("Gamma(mean 60, shape 4)", -1 / 60, lambda t: -np.log(-t), 1 / 4, rng.gamma(4, 60 / 4, N)),
]
rows = []
for name, theta, b, phi, sample in cases:
    rows.append({"distribution": name, "b'(theta)": d1(b, theta), "phi * b''(theta)": phi * d2(b, theta),
                 "simulated mean": sample.mean(), "simulated variance": sample.var()})
print(pd.DataFrame(rows).round(3).to_string(index=False))
```
<!--output-->
```text
           distribution  b'(theta)  phi * b''(theta)  simulated mean  simulated variance
    Normal(5, sigma²=4)        5.0              4.00           4.998               4.005
         Bernoulli(0.3)        0.3              0.21           0.300               0.210
             Poisson(3)        3.0              3.00           3.002               2.991
Gamma(mean 60, shape 4)       60.0            900.00          60.024             900.824
```

The two left-hand columns (computed only from $b$: $b'(\theta)$ and $\phi\,b''(\theta)$) match the mean and variance of the 400,000 draws, up to simulation error: for example, for the Gamma distribution, the formula gives a variance of 900 ($=\mu^2/\nu=60^2/4$) and the simulation 900.8; for Bernoulli, $0.3\times0.7=0.21$ in both cases. A single function $b$ is therefore enough to describe the mean and variance of each distribution.

> 🧪 **Why go to all this trouble?** Because everything that follows (the score, the Fisher information, the estimation algorithm, the deviance) depends only on $b$ and the link. We write the theory **just once**, and it holds for every distribution in the family.

### 2.1.4 Link functions

The **link** turns the mean into a linear predictor, $g(\mu)=\eta$. It has two roles: to guarantee that the predicted mean stays in its domain (a probability in $(0,1)$, a positive number…) and to set **the scale on which effects are additive**.

| Link | $g(\mu)$ | $\mu=g^{-1}(\eta)$ | Domain of $\mu$ | An effect $+\beta$ on $\eta$ means |
|---|---|---|---|---|
| identity | $\mu$ | $\eta$ | $\mathbb R$ | the mean increases by $\beta$ |
| log | $\log\mu$ | $e^\eta$ | $(0,\infty)$ | the mean is **multiplied** by $e^\beta$ |
| logit | $\log\frac{\mu}{1-\mu}$ | $\frac{1}{1+e^{-\eta}}$ | $(0,1)$ | the **odds** $\frac{\mu}{1-\mu}$ are multiplied by $e^\beta$ |
| inverse | $1/\mu$ | $1/\eta$ | $(0,\infty)$ | the inverse of the mean increases by $\beta$ |

The **canonical link** of a family is the one that makes $\theta=\eta$, that is, $g=(b')^{-1}$: logit for Bernoulli, log for Poisson, inverse for Gamma, identity for the normal. It has beautiful mathematical properties (the score equation simplifies, estimation converges very well), but it is **not an obligation**: the choice of link is a modeling choice, to be made according to the interpretation you want. The **log link is very often used for the Gamma distribution** (multiplicative effects on amounts), even though its canonical link is the inverse.

> 💡 **A numerical example: the log link.** Suppose that a customer who came from social media places 3 orders a year on average, and a customer of the shop places 3.6. With a log link, $\log\mu_{\text{Shop}}-\log\mu_{\text{Social}}=\beta$ gives $\beta=\log(3.6/3)=\log1.2\approx0.182$. We read: "the shop places **20% more orders**", a **multiplicative** effect: if a social media customer placed 10 orders, a shop customer would place 12. With an identity link, we would have said "0.6 more orders", an **additive** effect: but it is hardly plausible that the gap would stay at 0.6 for much more active customers.

### 2.1.5 Estimation: maximum likelihood and IRLS

The parameters $\beta$ are estimated by **maximum likelihood** (Volume I, section 3.2). The log-likelihood of the sample is $\ell(\beta)=\sum_i\Big[\dfrac{y_i\theta_i-b(\theta_i)}{\phi}+c(y_i,\phi)\Big]$, where $\theta_i$ depends on $\beta$ through $\mu_i=g^{-1}(x_i^\top\beta)$.

> 📐 **The score equations.** By the chain rule, $\dfrac{\partial\ell}{\partial\beta_j}=\sum_i\dfrac{\partial\ell_i}{\partial\theta_i}\dfrac{\partial\theta_i}{\partial\mu_i}\dfrac{\partial\mu_i}{\partial\eta_i}\dfrac{\partial\eta_i}{\partial\beta_j}$. Now $\dfrac{\partial\ell_i}{\partial\theta_i}=\dfrac{y_i-\mu_i}{\phi}$; $\dfrac{\partial\mu_i}{\partial\theta_i}=b''(\theta_i)=V(\mu_i)$, so $\dfrac{\partial\theta_i}{\partial\mu_i}=\dfrac1{V(\mu_i)}$; and $\dfrac{\partial\eta_i}{\partial\beta_j}=x_{ij}$. We obtain
> $$\frac{\partial\ell}{\partial\beta_j}=\frac1\phi\sum_{i=1}^n\frac{(y_i-\mu_i)\,x_{ij}}{V(\mu_i)}\,\frac{\partial\mu_i}{\partial\eta_i},\qquad j=0,\dots,p.$$
> These $p+1$ equations are **not linear** in $\beta$ (except for the normal distribution with the identity link), and in general have no explicit solution: a numerical method is needed.

We solve them with **Newton's method** (Volume I, section 1.5: replace the curve by its tangent; here, as with the gradient descent of section 1.3, we look for a zero of the gradient, but we also use the curvature), with one variation: we replace the second derivative of $\ell$ by its **expected value**, which brings in the **Fisher information** $I(\beta)=\dfrac1\phi X^\top WX$, where $W$ is the diagonal matrix of **weights**
$$W_i=\frac{1}{V(\mu_i)}\Big(\frac{\partial\mu_i}{\partial\eta_i}\Big)^2.$$
This is **Fisher scoring**: from a current value $\beta^{(t)}$,
$$\beta^{(t+1)}=\beta^{(t)}+\big(X^\top W X\big)^{-1}X^\top W\,\tilde e,\qquad \tilde e_i=(y_i-\mu_i)\frac{\partial\eta_i}{\partial\mu_i}.$$
Introduce the **working response** $z_i=\eta_i+(y_i-\mu_i)\dfrac{\partial\eta_i}{\partial\mu_i}$. A direct calculation shows that the update can be written
$$\boxed{\beta^{(t+1)}=\big(X^\top W X\big)^{-1}X^\top W\,z}$$
that is, **exactly the weighted least squares solution** of the regression of $z$ on $X$ with weights $W$. At each iteration, we recompute $\mu$, $W$ and $z$ with the current value of $\beta$, then solve a weighted regression: this is the **iteratively reweighted least squares** algorithm (**IRLS**). With the canonical link, Fisher scoring and Newton-Raphson coincide.

> 💡 **An intuitive reading of $z$ and $W$.** $z$ is "the response we would have observed if the model were linear around the current point": take the prediction $\eta_i$ and correct it by the gap $y_i-\mu_i$, converted to the scale of the predictor. $W_i$ says **how much we trust** observation $i$: a high weight where the variance is low. The most informative observations weigh the most.

**Worked by hand.** Take the smallest possible example: four customers, three of whom bought again, $y=(1,0,1,1)$, and a logistic model **with no variable**: $\eta_i=\beta$ for everyone. We know the solution is $\hat p=3/4$, so $\hat\beta=\log\frac{3/4}{1/4}=\log3\approx1.0986$. Let us watch IRLS find it. For the Bernoulli distribution with a logit link, $\frac{\partial\mu}{\partial\eta}=\mu(1-\mu)$, so $W=\mu(1-\mu)$ and $z_i=\eta+\dfrac{y_i-\mu}{\mu(1-\mu)}$.

- **Start** $\beta^{(0)}=0$: $\mu=0.5$, $W=0.25$. The working responses are $z=0+\frac{1-0.5}{0.25}=2$ for a $y=1$ and $-2$ for the $y=0$. Weighted regression with no variable = weighted mean: $\beta^{(1)}=\dfrac{0.25\,(2-2+2+2)}{4\times0.25}=1.000$.
- **Iteration 2**: $\mu=\frac1{1+e^{-1}}\approx0.7311$, $W\approx0.1966$, $z\approx2.368$ (for $y=1$) and $\approx-2.718$ (for $y=0$), hence $\beta^{(2)}=\dfrac{3\times2.368-2.718}{4}\approx1.0963$.

We get close to $1.0986$ very quickly.

```python hide
y = np.array([1, 0, 1, 1])
beta = 0.0
for it in range(1, 6):
    eta = beta                      # model with no variable: eta = beta for everyone
    mu = 1 / (1 + np.exp(-eta))
    w = np.full(len(y), mu * (1 - mu))   # one weight per customer: (dmu/deta)² / V(mu) = mu(1-mu)
    z = eta + (y - mu) / w          # working response
    beta = np.sum(w * z) / np.sum(w)
    print(f"iteration {it}: mu = {mu:.4f}   W = {w[0]:.4f}   beta = {beta:.6f}")
print("exact value: log(3) =", round(np.log(3), 6))
```
<!--output-->
```text
iteration 1: mu = 0.5000   W = 0.2500   beta = 1.000000
iteration 2: mu = 0.7311   W = 0.1966   beta = 1.096339
iteration 3: mu = 0.7496   W = 0.1877   beta = 1.098611
iteration 4: mu = 0.7500   W = 0.1875   beta = 1.098612
iteration 5: mu = 0.7500   W = 0.1875   beta = 1.098612
exact value: log(3) = 1.098612
```

A program that carries on with these iterations (workbook, application 2.1) confirms it: four iterations are enough to get six exact decimals: $1.000000$, then $1.096339$, then $1.098611$, then $1.098612$. The first two values are exactly those of our hand calculation (1.000 then 1.0963). Notice the **speed of convergence**: the number of exact decimals almost doubles at each step, the signature of Newton's method. Compare with the gradient descent of Volume I, whose error shrinks only by a constant factor at each step.

**The algorithm in general.** For a matrix $X$, a vector $y$ and a "family" (the link, the derivative of the inverse link, the variance function), IRLS comes down to five steps: (1) initialize $\mu$ near $y$ and set $\eta=g(\mu)$; (2) compute the weights $W_i$ and the working response $z_i$; (3) solve the weighted regression of $z$ on $X$, which gives the new $\beta$; (4) recompute $\eta=X\beta$ and $\mu=g^{-1}(\eta)$; (5) repeat until $\eta$ stops moving. We have programmed it (workbook, application 2.1) and we use it behind the scenes in sections 2.2 and 2.3.

```python hide
from scipy.special import expit

FAMILIES = {
    # link, inverse link, dmu/deta (as a function of eta), variance function V(mu), initial value of mu
    "binomial": dict(link=lambda m: np.log(m / (1 - m)), inverse=expit,
                     dmu_deta=lambda e: expit(e) * (1 - expit(e)), variance=lambda m: m * (1 - m),
                     init=lambda y: (y + 0.5) / 2),
    "poisson": dict(link=np.log, inverse=np.exp, dmu_deta=np.exp, variance=lambda m: m,
                    init=lambda y: y + 0.5),
    "gamma_log": dict(link=np.log, inverse=np.exp, dmu_deta=np.exp, variance=lambda m: m**2,
                      init=lambda y: y),
}

def irls(X, y, family, tol=1e-10, max_iter=50):
    """Iteratively reweighted least squares. Returns the coefficients, their covariance matrix (phi = 1) and the details."""
    f = FAMILIES[family]
    mu = f["init"](y)
    eta = f["link"](mu)
    for it in range(1, max_iter + 1):
        w = f["dmu_deta"](eta) ** 2 / f["variance"](mu)          # weights W_i
        z = eta + (y - mu) / f["dmu_deta"](eta)                  # working response z_i
        XtW = X.T * w
        beta = np.linalg.solve(XtW @ X, XtW @ z)                 # weighted regression of z on X
        new_eta = X @ beta
        converged = np.max(np.abs(new_eta - eta)) < tol
        eta, mu = new_eta, f["inverse"](new_eta)
        if converged:
            break
    w = f["dmu_deta"](eta) ** 2 / f["variance"](mu)
    cov = np.linalg.inv((X.T * w) @ X)                           # (X'WX)^-1: covariance if phi = 1
    return dict(beta=beta, cov=cov, mu=mu, eta=eta, w=w, iterations=it)

# Test 1: the four-customer example
ones = np.ones((4, 1))
r = irls(ones, y.astype(float), "binomial")
print("logistic, 4 customers: beta =", r["beta"].round(6), "in", r["iterations"], "iterations")

# Test 2: Poisson with no variable on the real data: the solution must be log(mean)
nb = customers["orders_per_year"].to_numpy(dtype=float)
r = irls(np.ones((len(nb), 1)), nb, "poisson")
print("Poisson, 2000 customers: beta =", r["beta"].round(6), "| log(mean) =", round(float(np.log(nb.mean())), 6), "| iterations:", r["iterations"])
```
<!--output-->
```text
logistic, 4 customers: beta = [1.098612] in 5 iterations
Poisson, 2000 customers: beta = [1.356608] | log(mean) = 1.356608 | iterations: 6
```

In both cases, IRLS finds the solution known in advance, in 5 and 6 iterations. For Poisson with no variable, the solution must be $\hat\beta=\log\bar y$ (check: $\log 3.883\approx1.3566$), which confirms that our function does what we expect of real software.

> 💡 **What `statsmodels` really does.** The function `sm.GLM(...).fit()` uses exactly this algorithm (IRLS by default). The only differences are engineering details: starting values, stopping criterion, more careful numerical computation. In section 2.2.5, we will compare our function with theirs on a real model.

### 2.1.6 The three tests

Once $\hat\beta$ is obtained, maximum likelihood theory (Volume I, section 3.2) gives the precision and the tests, for large enough samples:

- **Precision.** $\widehat{\mathrm{Var}}(\hat\beta)\approx\phi\,(X^\top WX)^{-1}$: this is exactly the matrix our IRLS program computes (for $\phi=1$), evaluated at $\hat\beta$. The **standard errors** are the square roots of its diagonal.
- **Wald test** for one coefficient: $z_j=\hat\beta_j/\mathrm{se}(\hat\beta_j)$, compared with a normal distribution. This is the test shown in all software output. It is simple, but can be misleading when the effect is large or the sample small.
- **Likelihood ratio test** (LR) to compare two nested models: $2(\ell_1-\ell_0)\approx\chi^2_q$, where $q$ is the number of extra parameters. It is generally more reliable than Wald; we study it in 2.4 through the **deviance**.
- **Score test**, which only requires fitting the reduced model: rarely used directly, it is at the origin of many classical tests (for example Pearson's chi-squared).

When $\phi$ is unknown (Gamma, normal), we estimate it; when $\phi=1$ is imposed (Bernoulli, Poisson), we must **check** that this assumption is reasonable: this is the problem of **overdispersion**, which we will meet as early as section 2.3.

> ⚠️ **The pitfalls of the GLM framework.** (1) **Independence of the observations** is assumed: repeated measurements on the same customer do not satisfy it (see mixed models, section 1.7). (2) The choice of family imposes the **variance–mean** relation: a wrong family gives wrong standard errors, even if the coefficients are correct. (3) The coefficients are **never read on the scale of $\mu$** but on that of the predictor: log-odds for the logistic model, log-rate for Poisson.

> 📒 **Practice.** Workbook, chapter 2: application 2.1, exercises 2.4 and 2.14.

> ✅ **Key takeaways**
> - A GLM = a **distribution** from the exponential family + a **linear predictor** $x^\top\beta$ + a **link** $g(\mu)=x^\top\beta$.
> - For the exponential family, $E[Y]=b'(\theta)$ and $\mathrm{Var}(Y)=\phi\,V(\mu)$: the family sets the **form of the variance** (constant, $\mu$, $\mu^2$, $\mu(1-\mu)$…).
> - The link sets the scale on which effects are additive: identity (additive), log (multiplicative), logit (multiplicative on the odds).
> - Estimation is **maximum likelihood** solved by **IRLS**: a sequence of weighted regressions. The standard errors come from $(X^\top WX)^{-1}$.
> - Three tests (Wald, likelihood ratio, score); the likelihood ratio, through the deviance, is the most reliable.
