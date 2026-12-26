# Chapter 2: Generalized Linear Models

> "Linear regression answers the question: *by how much does the mean change?*
> Generalized linear models answer the same question **for data that are not continuous, symmetric measurements**."

In chapter 1, we learned to explain a **continuous** variable (the amount of an order, a length of time) with other variables, using a line, a plane, a hyperplane. But look at the questions the owner really asks:

- "*Will this customer buy again within twelve months?*": the answer is **yes or no** (0 or 1);
- "*How many orders will they place this year?*": the answer is a **whole number** (0, 1, 2, 3…);
- "*How much will they spend?*": the answer is a **positive amount**, very skewed, sometimes zero.

There is nothing "normal" about these three variables: they take only two values, or only whole numbers, or only positive values. A least squares line suits them very badly: it predicts probabilities that are negative or above 1, it ignores the fact that the spread grows with the mean, it assumes symmetric errors that do not exist.

**Generalized linear models** (GLMs) fix this with a very simple idea, due to Nelder and Wedderburn (1972): keep what worked in linear regression (a **linear predictor** $x^\top\beta$, which combines the explanatory variables in a weighted sum) and change two things: the **distribution** of the response variable, and the **link** between the mean and the linear predictor. Linear regression becomes just one special case; **logistic regression** (yes/no), **Poisson regression** (counts) and **Gamma regression** (positive amounts) are three others, with **a single theory** and **a single estimation algorithm**.

## The path through this chapter

- **2.1 The GLM framework**: why the line is no longer enough; the three ingredients (distribution, linear predictor, link); the exponential family; the iteratively reweighted least squares algorithm (IRLS), followed step by step.
- **2.2 Logistic regression**: explaining a yes/no; odds and odds ratios; marginal effects; ROC, AUC, calibration.
- **2.3 Poisson and Gamma regression**: explaining a count (with exposure, overdispersion, the negative binomial distribution) and a positive amount.
- **2.4 Deviance, goodness of fit, model checking**: comparing nested models, reading residuals, spotting a model that does not hold up.
- ➕ **Going further**: generalized additive models, GAMs (2.5); zero-inflated and overdispersed models, and the Tweedie distribution (2.6).
- **Chapter summary**, with "the truth revealed": what our models recovered of the simulated mechanism.

> 📒 **The workbook.** The detailed calculations (IRLS programmed by hand, checks, model evaluations), nine guided applications and fourteen solved exercises are in the **workbook of exercises and applications**, chapter 2. The book points to it with a `📒 Practice` line at the end of each section.

> 💡 **The common thread: 2,000 customers of the shop.** We work on the file `data/customers.csv`: one customer per row, with their age, city, acquisition channel, annual spend, whether they bought again, and how many orders they placed. One column is special: `welcome_offer` (0 or 1) was **assigned at random** (the owner flipped a coin to decide who would receive a welcome voucher). We will come back to it: random assignment lets us answer "*does the offer make people buy again?*" without second thoughts.

> 📦 **The data are simulated.** As in Volume I, the dataset is made by a program (fixed seed), so that everyone can reproduce the same numbers. It has an enormous teaching advantage: **we know the truth**. At the end of the chapter we will reveal it, to see what our models recovered and what they missed. An additional file (`data/ch02-sessions.csv`, section 2.5) is also simulated; the dataset `data/satisfaction_survey.csv` (ratings from 1 to 5 by 1,200 respondents) is used in section 2.2.

> 🧭 **Tools.** The results come from `statsmodels` (R-style formulas: `"y ~ x1 + x2"`) and, for GAMs and the Tweedie distribution, from the R package `mgcv`, which also serves as a cross-check. The book shows only the essential calls: the rest of the code (checks, figures) is in the workbook and in the source files. For the theory of the earlier chapters, we refer you to Volume I (likelihood: section 3.2; tests: section 3.4) and to chapter 1 of this volume (linear regression, least squares).


## 2.1 The GLM framework

> 💡 **Intuition.** A linear regression says: "*the mean of $Y$ is a linear combination of the explanatory variables, and around that mean, $Y$ fluctuates like a normal distribution*". A GLM relaxes both halves of this sentence: the distribution around the mean can be **Bernoulli, Poisson, Gamma…**; and it is a **transformation** of the mean (the *link*) that is a linear combination. Everything else (estimation, tests, diagnostics) is the same machinery as for the least squares line, applied with **weights** that change at each iteration.

### 2.1.1 Why the line is no longer enough

Let us first look at our three response variables, without modeling anything.


Three variables, three natures. `repurchase_12m` takes only the values 0 and 1 (51% of customers bought again). `orders_per_year` is a count: 3.88 orders on average, but with a variance of 13.27, that is, **3.4 times the mean** (we will come back to this), and 13% of customers at zero. `annual_spend` is an amount: a mean of \$247 but a median of \$156.5 and a standard deviation of \$297 (larger than the mean): the signature of strong right skew, again with 13% of zeros (they are the same customers: no order, no spend).

**First problem: probabilities leave $[0,1]$.** To explain `repurchase_12m` (0 or 1) with a line, we fit what is called a **linear probability model**: $P(Y=1)=\beta_0+\beta_1x_1+\dots$, estimated by ordinary least squares. Let us use the customers who answered the satisfaction survey (section 2.2): for them we have two average ratings, `product_score` (questions 1 to 4) and `service_score` (questions 5 to 8). We fit the same model in two ways: by least squares (the **linear probability model**) and by a GLM with a Bernoulli distribution and a logit link.


```python
formula = "repurchase_12m ~ product_score + service_score + welcome_offer + age"
linear = smf.ols(formula, respondents).fit()
logistic = smf.glm(formula, respondents, family=sm.families.Binomial()).fit()
```


Let us be precise about what these two fits show. On our 1,212 respondents, the line predicts probabilities between $-0.071$ and $0.95$: only **3 customers** receive a negative "probability", and none exceeds 1. The drawback therefore remains modest *as long as we stay in the middle of the data* (which is why some practitioners, notably in economics, do use this approach at times). But as soon as we approach the extremes, the flaw in principle appears: for the "dream" customer (perfect ratings, offer received, 20 years old), the line announces **1.005**, a probability above 1; for the "nightmare" customer, it announces **$-0.355$**, a negative probability. Logistic regression answers 0.905 and 0.021: plausible values, never outside $[0,1]$. There is a second, quieter flaw: the variance of a 0/1 is $p(1-p)$, it **depends on the mean**, so the standard errors of the line are wrong.

**Second problem: the spread is not constant.** For a count, the larger the mean, the more the values spread out (think of a customer who orders once a year on average: they order 0, 1 or 2 times; a customer who orders 20 times on average: between 10 and 30). Linear regression assumes a **constant** variance (homoscedasticity). For a yes/no, the variance is $p(1-p)$: it too depends on the mean $p$. Let us look at the order counts, by channel.


The variance of the counts is **3.3 to 3.4 times their mean in each of the three channels**. Yet a Poisson distribution requires variance $=$ mean. Comparing the observed frequencies with those of a Poisson distribution with the same mean shows it unambiguously: a Poisson distribution with mean 3.88 would predict 2.1% of customers with zero orders, whereas we observe 13.0%; it would predict 0.2% of customers with 11 orders or more, whereas we observe 6.0%. The observed distribution is **flatter** than Poisson, with too many values at *each* end: this is **overdispersion**. We will deal with it in section 2.3.

**Third problem: positive, skewed amounts, with zeros.** An annual spend cannot be negative, its spread increases with its level (big customers vary by many more dollars than small ones) and there is a clump of customers at zero. A normal distribution is not suitable at all. Let us sum all this up in one figure.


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


A program that carries on with these iterations (workbook, application 2.1) confirms it: four iterations are enough to get six exact decimals: $1.000000$, then $1.096339$, then $1.098611$, then $1.098612$. The first two values are exactly those of our hand calculation (1.000 then 1.0963). Notice the **speed of convergence**: the number of exact decimals almost doubles at each step, the signature of Newton's method. Compare with the gradient descent of Volume I, whose error shrinks only by a constant factor at each step.

**The algorithm in general.** For a matrix $X$, a vector $y$ and a "family" (the link, the derivative of the inverse link, the variance function), IRLS comes down to five steps: (1) initialize $\mu$ near $y$ and set $\eta=g(\mu)$; (2) compute the weights $W_i$ and the working response $z_i$; (3) solve the weighted regression of $z$ on $X$, which gives the new $\beta$; (4) recompute $\eta=X\beta$ and $\mu=g^{-1}(\eta)$; (5) repeat until $\eta$ stops moving. We have programmed it (workbook, application 2.1) and we use it behind the scenes in sections 2.2 and 2.3.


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


## 2.2 Logistic regression

> 💡 **Intuition.** The owner sends a welcome voucher to half of her new customers, drawn at random. Twelve months later, she observes a single bit of information for each customer: did they **buy again** (1) or not (0)? She wants to know by how much the offer raises the chances of a repurchase, and how the other characteristics (age, acquisition channel, satisfaction) contribute. Logistic regression models the **probability** of buying again, but not directly: it models a transformation of that probability, the logarithm of the **odds**, which lives on the whole real line and lends itself to a linear model.

### 2.2.1 From probability to odds

If an event has probability $p$, its **odds** are $\dfrac{p}{1-p}$: the ratio between the chances that the event happens and the chances that it does not. A probability of $0.75$ gives odds of $3$ ("three to one"). The **logit** is the logarithm of the odds: $\operatorname{logit}(p)=\log\dfrac{p}{1-p}$.


```text
 probability p  odds p/(1-p)  logit = log(odds)
          0.05         0.053             -2.944
          0.10         0.111             -2.197
          0.25         0.333             -1.099
          0.50         1.000              0.000
          0.60         1.500              0.405
          0.75         3.000              1.099
          0.90         9.000              2.197
          0.95        19.000              2.944
```

Read the table in three steps. A probability of 0.5 corresponds to odds of 1 ("even odds") and a logit of 0. Symmetric probabilities have **opposite** logits: $0.25$ gives $-1.099$ and $0.75$ gives $+1.099$; $0.05$ gives $-2.944$ and $0.95$ gives $+2.944$. Finally, the logit **stretches the ends**: going from 90% to 95% hardly changes anything in probability (5 points), but the odds go from 9 to 19 and the logit from 2.2 to 2.9. This is precisely what lets us write a linear model without ever leaving $(0,1)$.

The logit is the function that turns a probability (in $(0,1)$) into any real number (in $(-\infty,+\infty)$); its inverse, the **logistic** function $\operatorname{expit}(\eta)=\dfrac1{1+e^{-\eta}}$, makes the return trip. It is what gives the curve its **S** shape.

### 2.2.2 The model

Customer $i$ has characteristics $x_i$ and an outcome $Y_i\in\{0,1\}$. The **logistic regression** model (the $\text{Bernoulli}$ + logit link case, the canonical link of the table in 2.1.3) states
$$Y_i\sim\text{Bernoulli}(p_i),\qquad \operatorname{logit}(p_i)=\log\frac{p_i}{1-p_i}=\beta_0+\beta_1x_{i1}+\dots+\beta_px_{ip},$$
or, equivalently, $p_i=\dfrac{1}{1+e^{-x_i^\top\beta}}$.

> 📐 **A second reading: the latent variable.** Imagine that each customer has a continuous "desire to buy again" $Y_i^*=x_i^\top\beta+\varepsilon_i$, which we do not observe; they buy again if this desire exceeds zero. If $\varepsilon_i$ follows the **logistic distribution** (with cumulative distribution function $F(t)=1/(1+e^{-t})$), then $P(Y_i=1)=P(\varepsilon_i>-x_i^\top\beta)=F(x_i^\top\beta)$ by symmetry: we recover exactly the logistic model. (If $\varepsilon_i$ were normal, we would get the **probit** model, a very close cousin.) This picture helps to see why the curve is an S: near $p=0.5$, a small change in desire tips many customers over; near 0 or 1, it takes a much bigger one.

**How do we read a coefficient?** If the variable $x_j$ increases by one unit, all else being equal, the logit increases by $\beta_j$, which means that the **odds are multiplied by $e^{\beta_j}$**: $e^{\beta_j}$ is an **odds ratio** (OR). An OR of 1 means "no effect"; above 1, the effect favors the event; below 1, it works against it. But on the **probability** scale, the effect is not constant:

```text
OR = 1.649
 p before  p after  gain (points)
     0.02    0.033          1.255
     0.10    0.155          5.483
     0.30    0.414         11.404
     0.50    0.622         12.246
     0.70    0.794          9.369
     0.90    0.937          3.686
     0.98    0.988          0.777
```

The same effect of $+0.5$ on the logit (an OR of 1.649) produces a gain of **12.2 points** when the starting probability is 50%, but only 5.5 points at 10%, 3.7 points at 90% and 1.3 points at 2%. The effect in percentage points is therefore **largest in the middle** and flattens out towards 0 and 1 (for a small effect, it is about $\beta\,p(1-p)$: here $0.5\times0.25=0.125$, or 12.5 points, at $p=0.5$, very close to 12.2). Practical conclusion: **a logistic coefficient is constant on the logit scale, not on the probability scale**; to speak in percentage points, you have to say *for which customer*.

### 2.2.3 A first model: the welcome offer alone

Let us start with the simplest model, a single binary variable: `welcome_offer`. Before fitting it, let us compute everything by hand from the cross table.


Without the offer, 441 customers out of 985 bought again (44.77%); with the offer, 578 out of 1,015 (56.95%). The corresponding odds are 0.8107 and 1.3227, hence an odds ratio of $1.3227/0.8107=1.6316$, or equivalently $(578\times544)/(437\times441)$: the "cross product" of the table. The logistic model gives `Intercept` $=-0.2099$, which is the logit of the group without the offer, and `welcome_offer` $=0.4895$, which is the logarithm of the odds ratio; its exponential is $1.6316$. The equality is **exact**, not approximate.

> 📐 **Why do we recover the table exactly?** With a single binary variable, the model has **two** parameters ($\beta_0,\beta_1$) for **two** groups: it is said to be **saturated**. The score equations, which for the canonical link are simply $\sum_i(y_i-\hat p_i)\,x_{ij}=0$ (see 2.2.5), then force the predicted proportion of each group to equal the observed proportion. So $\hat\beta_0=\operatorname{logit}(\hat p_{\text{without}})$ and $\hat\beta_0+\hat\beta_1=\operatorname{logit}(\hat p_{\text{with}})$, hence $\hat\beta_1$ = logarithm of the odds ratio of the table.

> ⚠️ **Odds ratio $\neq$ relative risk.** The customers who were sent the offer have their odds of buying again multiplied by about 1.6; yet the probability of buying again is only "multiplied" by about 1.27. The odds ratio **exaggerates** the relative risk when the event is common (here, about half of the customers buy again). Saying "the offer makes a repurchase 63% more likely" would be wrong: it makes it more likely by **12 percentage points**, or by 27% in relative terms. When the event is rare (less than 10%), the OR and the RR are almost identical; otherwise, they must be told apart.

### 2.2.4 The full model

Let us add age and the acquisition channel. With `statsmodels`, an R-style formula is all it takes; the reference category of the channel is the shop (we put it first in the list).

```python
model = smf.glm("repurchase_12m ~ welcome_offer + age + channel", customers, family=sm.families.Binomial()).fit()
print(model.summary().tables[1])
```
<!--output-->
```text
======================================================================================
                         coef    std err          z      P>|z|      [0.025      0.975]
--------------------------------------------------------------------------------------
Intercept              0.5885      0.185      3.175      0.001       0.225       0.952
channel[T.Social]     -0.4630      0.116     -4.008      0.000      -0.689      -0.237
channel[T.Website]    -0.1677      0.120     -1.402      0.161      -0.402       0.067
welcome_offer          0.4933      0.091      5.423      0.000       0.315       0.672
age                   -0.0155      0.004     -3.562      0.000      -0.024      -0.007
======================================================================================
```


Reading line by line (the coefficients are log-odds):

- `welcome_offer`: $+0.493$ (standard error 0.091, $z=5.42$): the offer clearly raises the odds of buying again.
- `channel[T.Social]`: $-0.463$ ($z=-4.01$): at a given age and offer, customers acquired through social media buy again less than those of the shop.
- `channel[T.Website]`: $-0.168$ ($p=0.161$): we cannot tell the website from the shop.
- `age`: $-0.0155$ per year ($z=-3.56$): older customers buy again a little less.
- `Intercept`: $0.5885$ is the logit of a shop customer, without the offer, **aged 0**: a meaningless extrapolation (it would help to *center* age, for example by subtracting 36).

Three numbers summarize the overall fit: the log-likelihood $-1{,}355.42$, the deviance $2{,}710.83$ and the AIC $2{,}720.83$. Notice that, for binary data, the deviance is exactly $-2\ell=2\times1{,}355.42$ (the log-likelihood of the saturated model is 0), and that the AIC is $-2\ell+2k=2{,}710.83+2\times5=2{,}720.83$ with $k=5$ parameters. We will come back to the deviance in section 2.4.

The coefficients are **log-odds**, which do not say much to anyone. We convert them into odds ratios, with their 95% confidence interval (take the exponential of the bounds of the coefficient's interval).

```text
                       OR  CI95 low  CI95 high  p-value
Intercept           1.801     1.253      2.590    0.001
channel[T.Social]   0.629     0.502      0.789    0.000
channel[T.Website]  0.846     0.669      1.069    0.161
welcome_offer       1.638     1.370      1.957    0.000
age                 0.985     0.976      0.993    0.000

OR for +10 years of age: 0.856
```

Odds ratios can be read directly:

- **Offer**: OR $=1.64$, 95% interval from 1.37 to 1.96. The offer multiplies the odds of buying again by a factor that lies, with 95% confidence, between 1.4 and 2.0.
- **Social** compared with the shop: OR $=0.63$ (from 0.50 to 0.79): the odds of buying again are about **37% lower**.
- **Website** compared with the shop: OR $=0.85$, interval from 0.67 to 1.07: the interval contains 1, no clear effect is demonstrated.
- **Age**: OR $=0.985$ per year; for **ten more years**, $e^{10\hat\beta}=0.856$: the odds are reduced by about 14%.

The interval of an OR is not symmetric around the OR: it is the exponential of a symmetric interval for the log-OR (the Wald interval, 2.1.6).

### 2.2.5 Estimation by hand: IRLS versus `statsmodels`

Let us take the IRLS algorithm of section 2.1.5 (programmed in the workbook, application 2.1) and apply it to this model, building the matrix $X$ (a column of 1s, then the variables) the way `statsmodels` does.


The two methods give the **same coefficients** (largest gap of the order of $10^{-14}$) and the **same standard errors** (largest gap of the order of $10^{-9}$), after only 5 iterations. Our little program, written from the theory of section 2.1, therefore faithfully reproduces what the software does: there is no magic behind `.fit()`. The standard errors come from the matrix $(X^\top WX)^{-1}$ computed at the final point.

> 📐 **A property of the canonical link.** For logistic regression, the score equation (2.1.5) simplifies: since $\frac{\partial\mu_i}{\partial\eta_i}=p_i(1-p_i)=V(p_i)$, we get $\sum_i(y_i-\hat p_i)\,x_{ij}=0$ for each column $x_j$, including the column of 1s. Two consequences: (1) the sum of the predicted probabilities equals the number of "yes" observed; (2) the residuals $y_i-\hat p_i$ are **orthogonal** to each explanatory variable. Let us check.


The sums of residuals are zero (up to rounding) and the sum of the predicted probabilities, $1{,}019$, is **exactly** the number of customers who bought again. This is an excellent checking habit: if, after a logistic fit **with an intercept**, these two numbers differ, the algorithm has not converged.

### 2.2.6 Probabilities and marginal effects

An odds ratio says "by how much the odds are multiplied"; but the owner wants to know *by how many percentage points* the offer raises the probability of buying again. There are two ways to answer.

**For a given profile.** Take a 36-year-old customer acquired through social media, with or without the offer.


**On average over all customers** (average marginal effect). For *each* customer, we compute their predicted probability as if they had the offer, then as if they did not, and average the difference. Since the offer was **assigned at random**, this quantity directly estimates the average causal effect of the offer on the probability of buying again.


For this profile (social media, 36 years old), the offer takes the probability of buying again from 39.4% to 51.5%, a gain of **12.2 points** (the hand calculation matches `predict`). On average over the 2,000 customers, the marginal effect of the offer is **12.07 points**, very close to the raw difference in rates (12.17 points): this is to be expected, since the offer was drawn at random. The `get_margeff` function of `statsmodels` gives the same figure (0.1207) with a confidence interval of **7.8 to 16.4 points**. As for age, one more year reduces the probability of buying again by about **0.38 points** on average (0.0038 in the `statsmodels` table), or about 3.8 points for ten years. Note that these effects, expressed in points, are **averages**: they vary from one customer to another (2.2.2).

> 💡 **Why the raw difference and the model's effect are close.** When the treatment is assigned at random, it is (on average) independent of age and channel: adjusting for these variables sharpens the estimate, but does not move it much. In an **observational** study (where the customers choose), the two figures could be very different; that is the subject of chapter 7 (causal inference).

### 2.2.7 Using more information: the survey scores

For about 60% of the customers, we have two scores from the satisfaction questionnaire: `product_score` (mean of questions 1 to 4) and `service_score` (questions 5 to 8). Let us add them to the model, **on the respondents only** (the customers who did not answer have no scores).


On the 1,212 respondents, both scores are strongly associated with repurchase: one more point on the **product score** multiplies the odds by **2.15** (from 1.78 to 2.59), one more point on the **service score** by **1.52** (from 1.29 to 1.80). Since the scores do not have the same spread (standard deviations 0.69 and 0.73), let us compare them per standard deviation: $e^{0.764\times0.69}\approx1.69$ for the products, $e^{0.420\times0.73}\approx1.36$ for the service. Both matter, with an edge for the quality of the products. The AIC drops from 1,652.3 to 1,545.2: the gain is considerable (more than 100 points).

One instructive detail: the OR of the offer goes from **1.749** (without the scores) to **1.834** (with the scores), even though the offer is drawn at random and is therefore not correlated with the scores: no confounding bias can explain this change. This is a classical phenomenon, the **non-collapsibility** of the odds ratio: when you add to the model a variable that predicts the outcome well, the OR of the treatment variable changes, even without confounding, because you go from an OR *averaged over the population* to an OR *conditional on the scores*. This does not happen with differences in probabilities or with the coefficients of a linear regression. One more reason to prefer marginal effects in percentage points when you communicate.

### 2.2.8 Evaluating a classification model: confusion matrix, ROC, AUC, calibration

A logistic model returns a **probability**. We can use it in two ways: (a) as a **score** to rank customers (whom should we contact first?), (b) as a **decision rule**: we predict "buys again" if $\hat p$ exceeds a threshold. The two are judged differently.

**Confusion matrix.** At a given threshold, we compare the prediction (0/1) with the actual outcome.


Among the 1,212 respondents, 612 bought again (50.5%): a model that always answered "yes" would have an accuracy of 50.5%. At the threshold of 0.5, the matrix gives 406 true positives, 228 false positives, 206 false negatives and 372 true negatives: accuracy 64.2%, sensitivity 66.3% (among those who buy again, 66% are spotted), specificity 62.0%. By **lowering the threshold to 0.4**, we spot more repurchases (sensitivity 83.7%) at the cost of more false alarms (specificity 41.2%); by **raising it to 0.6**, the opposite (sensitivity 44.1%, specificity 81.3%, but a precision of 70.7%). Accuracy stays almost the same (between 62.5% and 64.2%): it is a summary that **hides** the trade-off. The right threshold depends on the cost of each type of error.

**ROC curve and AUC.** Rather than choosing one threshold, we look at **all** thresholds at once: the ROC curve plots sensitivity (true positive rate) against $1-{}$specificity (false positive rate). The **AUC** (*area under the curve*) is the area under this curve. It has a very telling interpretation: it is the **probability that a customer picked at random among those who bought again has a higher score than a customer picked at random among those who did not** (with ties counting for half). Let us check it by computing the AUC in three ways.


The three calculations give the **same value**, 0.6975: the area under the ROC curve really is the probability that a customer who bought again has a higher score than one who did not. A model with no ranking power would have an AUC of 0.5; a perfect model, 1. The model without the survey scores only reaches **0.599**: the scores take the AUC from 0.60 to 0.70, a sizable gain. Both values remain modest: predicting individual behavior is hard (and our simulated dataset really does contain a lot of chance).

**Calibration.** A good ranking is not always enough: if we want to use $\hat p$ as a **real probability** (for example to compute an expected gain), it must be *calibrated*: among the customers to whom the model gives 70%, about 70% should have bought again. We check this by grouping the customers by tenths of the score.


![Left: ROC curves of the repurchase model with and without the survey scores. Right: calibration curve; the dotted diagonal represents a perfectly calibrated model.](figures/ch02-roc-calibration.png)

On the left, the blue curve (with the scores) is everywhere above the orange curve (without the scores): at the same rate of false alarms, it spots more repurchases. On the right, the points broadly follow the diagonal: the model is **fairly well calibrated**. A few gaps are visible (second tenth: 30.8% predicted, 20.7% observed), but with about 121 customers per tenth, the standard error of an observed proportion is at most $\sqrt{0.25/121}\approx4.5$ points: a gap of 10 points (about two standard errors) in ten classes is nothing to worry about. We will see a formal test in 2.4.4 (Hosmer-Lemeshow).

> ⚠️ **Evaluating on the data used for fitting is optimistic.** The model has seen the answers we ask it to "predict". For an honest estimate, we split the data: we fit on one part (training) and evaluate on the other (test). This is the central subject of Volume III; here is a foretaste (workbook, application 2.3).


The test AUC (0.719) is *higher* than the training AUC (0.684): this is not an anomaly. With 364 test customers (about 180 per class), the uncertainty on an AUC is of the order of $\sqrt{0.7\times0.3/180}\approx0.03$: a single random split does not let us conclude either that there is overfitting or that there is none. On average, the test AUC tends to be a little lower than the training AUC, and for a reliable estimate we **repeat** the split (cross-validation, Volume III). Remember the principle: **never evaluate a model on the data that fitted it**.

### 2.2.9 Pitfalls of logistic regression

**Perfect separation.** If some combination of the variables separates the 0s from the 1s **perfectly**, the likelihood has no maximum: it keeps increasing as the coefficients grow. A tiny example: six customers, three who did not buy again, with 1, 2 and 3 previous purchases, and three who did, with 4, 5 and 6.


`statsmodels` did not crash, but it did **warn** us: the predicted probabilities round to 0.0 and 1.0 (the model classifies perfectly), and the estimated slope (41.2) is meaningless: its standard error is in the tens of thousands. The algorithm did not stop because it found a maximum, but because the likelihood became almost flat: the "true" solution is infinite, and the displayed values depend on the details of the algorithm. **Never trust a coefficient that comes with this warning.** The classical remedies are to group or remove the variable at fault, to add a penalty (regularization, section 1.5) or to use Firth's logistic regression (for example the R package `logistf`).

**Other pitfalls.** (1) **Choosing the 0.5 threshold by reflex**: the right threshold depends on the relative costs of a false positive and a false negative (sending an unnecessary reminder costs little, missing a valuable customer costs a lot). (2) **Rare events**: with 1% of "yes", you get 99% accuracy by always answering "no"; look at sensitivity, precision, the AUC. (3) **Reading an OR as a relative risk** (2.2.3). (4) **Forgetting the functional form**: the model assumes that the effect of each variable is **linear on the logit**; if the effect is hump-shaped (section 2.5), "plain" logistic regression misses it.

> 📒 **Practice.** Workbook, chapter 2: applications 2.2 and 2.3, exercises 2.1, 2.2, 2.10 and 2.11.

> ✅ **Key takeaways**
> - The logistic model states $\operatorname{logit}(p)=x^\top\beta$: the coefficients are **log-odds**, $e^{\beta_j}$ is an **odds ratio**.
> - The odds ratio is not a relative risk: it overstates it when the event is common. To speak in percentage points, compute **predicted probabilities** and **average marginal effects**.
> - With a treatment drawn at random, the average marginal effect of the treatment variable estimates its average causal effect.
> - Estimation is done by IRLS; with the canonical link, $\sum_i(y_i-\hat p_i)x_{ij}=0$: the predicted probabilities have the right mean.
> - A model is judged on its **ranking** (AUC, sensitivity/specificity at a threshold) **and** on its **calibration**, preferably on data **not used** for fitting.
> - Watch out for perfect separation, the choice of threshold and rare events.


## 2.3 Poisson and Gamma regression

> 💡 **Intuition.** The owner would like to understand **how many** orders a customer places in the year, and **how much** they spend. In both cases, the mean is strictly positive and the effects are mostly **multiplicative**: a more active customer orders 20% more, whatever their starting level. This is exactly the job of the **log link**. For counts, we combine it with the **Poisson** distribution (or a more flexible variant); for positive amounts, with the **Gamma** distribution.

### 2.3.1 Counting: the Poisson model

For a count $Y_i\in\{0,1,2,\dots\}$ (see Volume I, section 2.2, for the Poisson distribution), the **Poisson regression** model states
$$Y_i\sim\text{Poisson}(\mu_i),\qquad \log\mu_i=\beta_0+\beta_1x_{i1}+\dots+\beta_px_{ip}.$$
This is the case $b(\theta)=e^\theta$ of the table in 2.1.3, with its canonical link, the log. An effect $\beta_j$ has a **multiplicative** interpretation: when $x_j$ increases by one unit, the mean number of orders is multiplied by $e^{\beta_j}$, called the **rate ratio** (RR).

Let us start with the simplest case: a single categorical variable, the acquisition channel.


The exponentials of the Poisson coefficients are **exactly** the ratios of the observed means: $3.4645/4.1369=0.8375$ for the Social channel versus the shop, $4.1971/4.1369=1.0145$ for the website, and $e^{\text{Intercept}}=4.1369$ is the mean of the shop. This is the same phenomenon as in 2.2.3: with a single categorical variable, the model is saturated and, since the log is the canonical link of Poisson, the score equation $\sum_i(y_i-\hat\mu_i)x_{ij}=0$ forces the predicted mean of each group to be its observed mean.

Now let us add age and the welcome offer.

```python
poisson = smf.glm("orders_per_year ~ age + channel + welcome_offer", customers, family=sm.families.Poisson()).fit()
ci = poisson.conf_int()
rr = pd.DataFrame({"coef": poisson.params, "RR": np.exp(poisson.params), "CI95 low": np.exp(ci[0]), "CI95 high": np.exp(ci[1]),
                   "p": poisson.pvalues})
print(rr.round(4).to_string())
```
<!--output-->
```text
                      coef      RR  CI95 low  CI95 high       p
Intercept           1.4637  4.3218    3.9509     4.7275  0.0000
channel[T.Social]  -0.1762  0.8385    0.7923     0.8873  0.0000
channel[T.Website]  0.0151  1.0152    0.9594     1.0742  0.6008
age                -0.0010  0.9990    0.9969     1.0011  0.3675
welcome_offer      -0.0189  0.9813    0.9385     1.0259  0.4051
```

At a given offer and age, a customer acquired through **social media** places on average **16% fewer orders** than a customer of the shop (RR $=0.84$, interval from 0.79 to 0.89). The website cannot be told apart from the shop (RR $=1.015$, $p=0.60$). **Age** has no detectable effect on the number of orders (RR $=0.999$ per year, $p=0.37$), and neither does the **welcome offer** (RR $=0.98$, $p=0.41$): the offer raises the *probability* of buying again (section 2.2), but not the *number* of orders. "No detectable effect" is not "zero effect": the confidence intervals say what size of effect remains plausible (for the offer, from $-6\%$ to $+3\%$).

> ⚠️ **Treat these p-values with great caution.** They assume that the variance equals the mean, as the Poisson distribution requires. We will see that this assumption is very wrong here (2.3.3), which makes the standard errors too small and the p-values too optimistic.

### 2.3.2 When customers have not been observed for the same length of time: exposure

So far, all customers have been observed for **12 months**. What if some were observed for three months and others for twelve? We cannot compare their numbers of orders directly: a customer observed four times longer has, all else being equal, four times more orders. So we model the **rate** (orders per month) and not the raw number: if $t_i$ is the length of observation (the **exposure**) and $\lambda_i$ the monthly rate, $\mu_i=t_i\lambda_i$, so
$$\log\mu_i=\log t_i+x_i^\top\beta.$$
The term $\log t_i$ is an **offset**: a variable whose coefficient is forced to equal 1. Let us see what happens if we forget it. We simulate (seed 23) 1,500 new customers observed for 3, 6, 9 or 12 months; some of the customers (38%) subscribe to the newsletter, but long-standing customers (long observation) are **more often subscribers**. The **true** effect of the newsletter is to multiply the order rate by 1.2.


The newsletter subscribers (38% of the sample) are observed for **9.05 months** on average, against **6.44 months** for the others. The model without the offset therefore compares customers observed for very different lengths of time, and credits the newsletter with the effect of time: it announces an RR of **1.69** when the true one is 1.2. With the offset $\log(\text{months})$, we recover **1.202**, with a confidence interval (1.136 to 1.272) that contains the truth; it is also the ratio of the two rates of the table (in orders per customer-month), $0.4744/0.3947=1.202$. Finally, if we let the model estimate the coefficient of $\log(\text{months})$ freely, it finds **1.017**: very close to 1, which justifies imposing the offset. Here the length of observation is a **confounder**: it influences both the treatment (long-standing customers subscribe more often) and the outcome (they have had more time to order).

> 💡 **An offset means a rate.** The idea behind all this: the right quantity to compare is the number of orders **per customer-month**. With an offset, the Poisson model compares exactly rates. (For a model with a single binary variable, the RR with the offset is the ratio of the rates observed in the table above.)

### 2.3.3 When the variance exceeds the mean: overdispersion

The Poisson distribution requires $\mathrm{Var}(Y)=\mu$ ($\phi=1$). But in 2.1.1 we saw that the variance of the orders was 3.4 times the mean. A Poisson model can have good coefficients and very bad standard errors: we must **measure** this overdispersion.

**Two simple statistics.** If the model is correct, the Pearson statistic $X^2=\sum_i\dfrac{(y_i-\hat\mu_i)^2}{\hat\mu_i}$ and the deviance are roughly equal to their degrees of freedom ($n-p$); their ratios to the degrees of freedom should be close to 1. From this we get an estimate of the dispersion, $\hat\phi=X^2/(n-p)$.


The Pearson statistic is 6,774.2 for 1,995 degrees of freedom: $\hat\phi=3.40$, and the deviance divided by the degrees of freedom is 3.15. Both are **very far from 1**. The Cameron-Trivedi test estimates the overdispersion parameter directly: $\hat\alpha=0.609$ with a $t$ statistic of 12.5: the overdispersion is highly significant. Our counts therefore have a variance of roughly $\mu+0.6\mu^2$, not $\mu$.

**Three ways to respond.**

1. **Quasi-Poisson**: keep the Poisson coefficients and **inflate the standard errors** by $\sqrt{\hat\phi}$. This is the simplest solution.
2. **Robust standard errors** (the "sandwich"): assume nothing about the form of the variance and estimate the variability of $\hat\beta$ directly.
3. **Negative binomial distribution**: replace Poisson with a more dispersed distribution.

Let us write down the third one first. The negative binomial distribution (NB2) is a **mixture of Poissons**: we assume that customer $i$ has their *own* order rate $\lambda_i$, which is **random**, with mean $\mu_i$ and a Gamma distribution, and that, given $\lambda_i$, their number of orders is Poisson.

> 📐 **Proposition.** If $Y\mid\lambda\sim\text{Poisson}(\lambda)$ and $\lambda\sim\text{Gamma}$ with mean $\mu$ and variance $\alpha\mu^2$, then $E[Y]=\mu$ and $\mathrm{Var}(Y)=\mu+\alpha\mu^2$.
>
> *Proof.* By the law of total expectation, $E[Y]=E\big[E[Y\mid\lambda]\big]=E[\lambda]=\mu$. By the law of total variance, $\mathrm{Var}(Y)=E\big[\mathrm{Var}(Y\mid\lambda)\big]+\mathrm{Var}\big(E[Y\mid\lambda]\big)=E[\lambda]+\mathrm{Var}(\lambda)=\mu+\alpha\mu^2$. $\square$

The parameter $\alpha\ge0$ measures the heterogeneity between customers; $\alpha=0$ gives back Poisson. The variance is a **quadratic function** of the mean, which suits many real counts. A simulation (workbook, application 2.4) confirms the proposition; we can then fit the four models: Poisson, quasi-Poisson, Poisson with robust standard errors, and negative binomial.


Three observations. (1) The simulation confirms the proposition: simulated variance 13.64 against 13.60 from the formula $\mu+\alpha\mu^2$ with $\mu=4$ and $\alpha=0.6$. (2) The **coefficients** of Poisson and of the negative binomial are almost identical (for example $-0.176$ for the Social channel in both cases): overdispersion does not bias the estimated mean, provided the mean itself is well modeled. (3) The **standard errors** of Poisson are too small: 0.0289 for the Social channel, against 0.0532 (quasi-Poisson), 0.0529 (robust) and 0.0520 (negative binomial). The three corrections agree, and the quasi-Poisson/Poisson ratio is exactly $\sqrt{\hat\phi}=1.843$, as announced. Here the conclusions do not change (the effect of the Social channel remains significant: $z=-0.176/0.053\approx-3.3$), but in a borderline case, the too-small standard error of Poisson would have turned a doubtful effect into a "significant" one.

The negative binomial estimates $\hat\alpha=0.584$ (interval from 0.528 to 0.639), consistent with the Cameron-Trivedi estimate, and brings the AIC down from 11,715.5 to 9,768.7: a gain of nearly 1,950 points. The likelihood ratio is 1,948.8, a p-value of about $10^{-425}$: the overdispersion is beyond dispute.

> 📐 **A subtlety of the likelihood ratio test.** Testing $\alpha=0$ means testing a parameter **on the boundary** of its domain ($\alpha\ge0$). In that case, the distribution of $2(\ell_{NB}-\ell_{Poisson})$ under $H_0$ is not a chi-squared with 1 df, but an equal **mixture** of a mass at 0 and a chi-squared with 1 df: the correct p-value is half that of the chi-squared, hence the factor $0.5$ in the code. Here the gap is so large that the conclusion does not change.

To judge whether the negative binomial describes **the whole distribution** of the counts better, let us compare the observed frequencies with the frequencies each model predicts (the average, over all customers, of the predicted probabilities of each value).


![Distribution of the number of orders per customer (bars) and distributions predicted by the Poisson model (orange) and by the negative binomial model (blue).](figures/ch02-poisson-vs-nb.png)

The fitted Poisson distribution (orange curve) has the wrong shape: it predicts a peak at 3 orders (about 20% of customers) that does not exist in the data, only 2.2% of customers with zero orders (13.0% observed) and not enough very active customers. The negative binomial (blue) follows the bars almost perfectly: 13.3% at zero, 15.7% at one order, a correct tail. The mean absolute gap to the observed frequencies is about **ten times smaller** (0.0035 against 0.033). Notice that the negative binomial reproduces the apparent **excess of zeros** all by itself: we will see in section 2.6 whether a "zero-inflated" model adds anything more.

### 2.3.4 Modeling amounts: the Gamma distribution

Spending is **positive**, **skewed**, and its spread grows with its level: a customer who spends \$1,000 varies by many more dollars than a customer who spends \$50. A remarkable property of the **Gamma** distribution is that its **coefficient of variation** $\sqrt{\mathrm{Var}}/\mu$ is **constant**: with $\mathrm{Var}(Y)=\phi\mu^2$, it equals $\sqrt\phi$, whatever $\mu$ is. This is exactly what we often observe with amounts (an uncertainty *proportional* to the level). The **Gamma regression model with a log link** states
$$Y_i\sim\text{Gamma}(\text{mean }\mu_i,\ \mathrm{Var}=\phi\mu_i^2),\qquad \log\mu_i=x_i^\top\beta.$$
A coefficient $\beta_j$ again multiplies the mean by $e^{\beta_j}$. We cannot include the customers at zero (the Gamma distribution is strictly positive), so we restrict ourselves to the **buyers**, and the effects must be read "*among customers who bought*". Section 2.6 will show how to deal with the zeros.


Among the 1,740 buyers (87% of customers), the mean spend is \$283.9 and the median \$193.4. The effects read as percentages of the mean spend, **among buyers**:

- **Social**: $e^{-0.499}=0.61$: buyers acquired through social media spend about **39% less** than those of the shop ($p<0.001$).
- **Website**: $e^{-0.152}=0.86$: about 14% less than the shop ($p=0.015$).
- **Age**: $+0.0075$ per year, that is, $+0.75\%$ per year and $e^{0.075}\approx1.078$, or $+7.8\%$, for ten years ($p=0.001$): older customers spend a little more.
- **Offer**: no detectable effect ($p=0.84$).

The estimated dispersion is $\hat\phi=1.009$, so a **coefficient of variation of about 1**: the standard deviation of spend is roughly equal to its mean (as for an exponential distribution, the special case of the Gamma with shape 1). This is a large dispersion, explained here by the fact that an annual spend combines a number of orders (very variable) and an average order value (variable too).

**Estimation by hand.** Our IRLS program (2.1.5; workbook, application 2.5) also handles the Gamma distribution with a log link. For the Gamma distribution, the dispersion $\phi$ is unknown; we estimate it by $\hat\phi=X^2/(n-p)$ and multiply the covariance matrix by $\hat\phi$.


Our IRLS and `statsmodels` give the same coefficients, the same standard errors (to five decimals) and the same dispersion ($\hat\phi=1.0088$). Notice the number of iterations: **11**, against 5 for logistic regression. The log link is not the canonical link of the Gamma distribution, so Fisher scoring is no longer identical to Newton's method and convergence is a little slower.

**Why not simply take the logarithm?** Another, very common approach is to regress $\log Y$ on $x$ by least squares, then read $e^{\beta_j}$. The two methods do **not** answer the same question:

- The regression of $\log Y$ models **$E[\log Y\mid x]$**. Going back to dollars with $e^{\hat\beta^\top x}$ gives an estimate of the **median** (or of the geometric mean), **not of the mean**: by Jensen's inequality, $E[\log Y]\le\log E[Y]$, so we systematically underestimate the mean. For a lognormal distribution with parameter $\sigma^2$, the missing factor is $e^{\sigma^2/2}$.
- Gamma regression models **$\log E[Y\mid x]$**: the mean, directly, with no correction.

The two almost coincide for ratios of means if the dispersion is constant, but not for **predictions in dollars** (and therefore not for total revenue).


The effects are of the same order for both methods (Social: $-0.499$ for Gamma, $-0.461$ for the regression on $\log y$; age: $0.0075$ in both cases), but the **predictions in dollars** are nothing alike. The mean of the Gamma predictions (\$284.0) matches the observed mean spend (\$283.9), and closely follows the observed mean of each channel (356.6 against 355.0 for the shop, 217.0 against 216.8 for Social). By contrast, $e^{\text{fitted}}$ from the regression on $\log y$ predicts **\$189.9** on average, a third less: it is the conditional median, not the mean. The gap shows in the intercept (5.609 against 5.198, a factor of $e^{0.41}\approx1.5$); it can be corrected with Duan's smearing factor (the result goes back up to \$283.1), but Gamma regression needs no correction.

> 💡 **Which one to prefer, and when?** If you care about the **mean** (forecast revenue, average cost), prefer Gamma with a log link: it directly models what you are looking for. If you care about the **typical value** and the logarithm is approximately normal, the regression on $\log y$ is correct, simple and fast. In all cases, **never back-transform** to $e^{\hat y_{\log}}$ and present it as "the predicted mean spend".

### 2.3.5 How do you choose your family?

| The response variable is… | Family | Usual link | Variance $V(\mu)$ | Example |
|---|---|---|---|---|
| continuous, symmetric, with constant spread | Normal | identity | $1$ | a price difference |
| a 0/1 | Bernoulli | logit | $\mu(1-\mu)$ | buying again or not |
| a count (variance $\approx$ mean) | Poisson | log | $\mu$ | orders per hour |
| an overdispersed count | negative binomial | log | $\mu+\alpha\mu^2$ | orders per customer |
| a positive amount, constant CV | Gamma | log (or inverse) | $\mu^2$ | spend of the buyers |
| an amount $\ge0$ with zeros | Tweedie (2.6) | log | $\mu^p,\ 1<p<2$ | spend of all customers |

> 🧪 **A common thread: the power of the variance.** In this table, the variance takes the form $\mu^p$ with $p=0$ (normal), $p=1$ (Poisson), $p=2$ (Gamma). The Tweedie distribution (section 2.6) is the family that fills in the values of $p$ between 1 and 2, and so covers the case of amounts with zeros.

> 📒 **Practice.** Workbook, chapter 2: applications 2.4 and 2.5, exercises 2.3, 2.6, 2.7 and 2.8.

> ✅ **Key takeaways**
> - Poisson: $\log\mu=x^\top\beta$; $e^{\beta_j}$ is a **rate ratio**. For different lengths of observation, add an **offset** $\log t_i$: forgetting it can produce a very wrong effect.
> - Poisson requires variance $=$ mean. **Measure** the overdispersion ($X^2/\text{df}$, Cameron-Trivedi test). Remedies: quasi-Poisson or robust standard errors (same coefficients, corrected standard errors), or the **negative binomial** ($\mathrm{Var}=\mu+\alpha\mu^2$, a mixture of Poissons).
> - Gamma (log link): for strictly positive amounts with a roughly constant coefficient of variation; it models the **mean**.
> - Regressing $\log y$ models something else (the median); do not back-transform without a correction.
> - Choosing the family means choosing the variance–mean relation.


## 2.4 Deviance, goodness of fit, model checking

> 💡 **Intuition.** A fitted model is not a **validated** model. In linear regression, we judged a model by its residual sum of squares (RSS) and its $R^2$. In a GLM, the equivalent of the RSS is the **deviance**: a measure of the gap between the fitted model and the best imaginable model. It is used to **compare** nested models (likelihood ratio test), and the **residuals** are used to detect what the model has not understood. In every case, the rule is the same: look at what is left *after* the fit.

### 2.4.1 Deviance

For each observation, we can imagine a "perfect" model that predicts exactly $y_i$: this is the **saturated model** (one parameter per observation). Its log-likelihood $\ell_{\text{sat}}$ is the largest possible. The **deviance** of a fitted model measures how far it lags behind this saturated model:
$$D=2\phi\big[\ell_{\text{sat}}-\ell(\hat\beta)\big]=\sum_{i=1}^n d(y_i,\hat\mu_i),$$
where $d(y,\mu)$ is the **unit deviance** of the observation (it depends on the family), and where $\phi=1$ for Bernoulli and Poisson. For grouped data with large enough groups, it is approximately a $\chi^2$. In a GLM, the deviance plays the role of the **residual sum of squares**: for the normal distribution, $d(y,\mu)=(y-\mu)^2$ and $D=\mathrm{RSS}$.

| Family | Unit deviance $d(y,\mu)$ |
|---|---|
| Normal | $(y-\mu)^2$ |
| Poisson | $2\big[y\log\frac{y}{\mu}-(y-\mu)\big]$ |
| Bernoulli | $2\big[y\log\frac{y}{\mu}+(1-y)\log\frac{1-y}{1-\mu}\big]$ (with the convention $0\log0=0$) |
| Gamma | $2\big[-\log\frac{y}{\mu}+\frac{y-\mu}{\mu}\big]$ |

**Worked by hand.** Four customers placed $y=(2,5,3,8)$ orders; the model with no variable (Poisson) estimates $\hat\mu=\bar y=4.5$ for everyone. The deviance is $D=2\sum_i\big[y_i\log\frac{y_i}{\hat\mu}-(y_i-\hat\mu)\big]$; since $\sum(y_i-\hat\mu)=0$, what remains is $D=2\sum y_i\log\frac{y_i}{4.5}$. Term by term: $2\log\frac{2}{4.5}=-1.622$; $5\log\frac{5}{4.5}=0.527$; $3\log\frac{3}{4.5}=-1.216$; $8\log\frac{8}{4.5}=4.603$. Their sum is $2.2915$, hence $D=4.583$. The Pearson statistic is $\sum\frac{(y_i-\hat\mu)^2}{\hat\mu}=\frac{6.25+0.25+2.25+12.25}{4.5}=4.667$: close to the deviance, as is generally the case.

A program confirms this calculation and extends it to the models of the previous sections (workbook, application 2.6).

```text
deviance by hand     : 4.5829
Pearson X² by hand   : 4.6667
deviance statsmodels : 4.5829 | Pearson statsmodels: 4.6667

   model  deviance (by hand)  deviance (statsmodels)  null deviance (by hand)  null deviance (statsmodels)  share of deviance explained
logistic            2710.830                2710.830                 2771.867                     2771.867                        0.022
 Poisson            6292.954                6292.954                 6357.639                     6357.639                        0.010
   Gamma            1389.349                1389.349                 1473.452                     1473.452                        0.057
```

In the four-customer example, our calculation (4.5829) and that of `statsmodels` agree, and so does the Pearson statistic (4.6667). For the three models of the previous sections, the deviance computed by hand is **identical** to the software's (for example 2,710.83 for the logistic model, 6,292.95 for Poisson, 1,389.35 for Gamma), and so is the null deviance. The share of deviance explained is **2.2%** for the logistic model, **1.0%** for Poisson and **5.7%** for Gamma: low values, typical of very random individual outcomes (whether a customer buys again, how many orders they place).

> 💡 **"Share of deviance explained".** The ratio $1-D/D_{\text{null}}$ is the analogue of $R^2$: it measures the fraction of the deviance of the model with no variable (the simplest possible) that we have managed to "explain". It is a pseudo-$R^2$, and it is **often low** for discrete individual data: a low pseudo-$R^2$ is not a flaw in itself (chance plays a large part), but it reminds us how much work remains.

> ⚠️ **The deviance of a binary model is not a goodness-of-fit test.** For individual 0/1 data, the deviance equals $-2\ell$ and does not follow a $\chi^2$; it is **pointless** to compare it with its degrees of freedom (see 2.4.4 for the right tool). For counts or grouped data with large enough numbers, on the other hand, the deviance and Pearson statistics divided by the degrees of freedom should be close to 1 if the model is correct.

### 2.4.2 Comparing nested models: the likelihood ratio test

Two models are **nested** if the smaller one is obtained by setting some coefficients of the larger one to zero. If the small model is correct, and if $\phi=1$ (Bernoulli, Poisson), the difference in deviance follows, for large samples, a $\chi^2$ whose number of degrees of freedom is the number of coefficients removed:
$$D_{\text{reduced}}-D_{\text{full}}=2\big[\ell_{\text{full}}-\ell_{\text{reduced}}\big]\ \approx\ \chi^2_q.$$
To remove a variable with $q+1$ levels (the channel has three: $q=2$), this difference tests its usefulness **as a whole**, which coefficient-by-coefficient Wald tests do not do.


For one variable, the test takes three lines: fit the model without it and see by how much the deviance increases. For the offer:

```python
full = smf.glm("repurchase_12m ~ welcome_offer + age + channel", customers, family=sm.families.Binomial()).fit()
no_offer = smf.glm("repurchase_12m ~ age + channel", customers, family=sm.families.Binomial()).fit()
delta = no_offer.deviance - full.deviance      # increase in deviance when the offer is removed
print(f"increase in deviance: {delta:.2f}  (p = {stats.chi2.sf(delta, 1):.1e})")
```
<!--output-->
```text
increase in deviance: 29.64  (p = 5.2e-08)
```


```text
    variable removed  D reduced - D full  p (likelihood ratio)  p (Wald)
      channel (2 df)             17.7355                0.0001    0.0001
          age (1 df)             12.7919                0.0003    0.0004
welcome_offer (1 df)             29.6401                0.0000    0.0000

deviance of the full model: 2710.83 | deviance without the offer: 2740.47
```

Removing the channel (2 coefficients) increases the deviance by 17.74 ($p=0.0001$); removing age, by 12.79 ($p=0.0003$); removing the offer, by 29.64 ($p<0.0001$): the deviance of the full model is 2,710.83, against 2,740.47 without the offer. The p-values of the likelihood ratio and those of Wald (which test the same hypotheses) are very close here (for example 0.0003 against 0.0004 for age): with 2,000 observations and modest effects, the two tests agree. The difference appears for small samples or very strong effects, where the likelihood ratio is the more reliable.

**When the dispersion $\phi$ is unknown** (Gamma, normal, quasi-Poisson), the difference in deviance divided by $\hat\phi$ is no longer an exact $\chi^2$: we use an $F$ test (as in linear regression),
$$F=\frac{(D_{\text{reduced}}-D_{\text{full}})/q}{\hat\phi_{\text{full}}}\ \sim\ F_{q,\;n-p}.$$
Let us apply it to the Gamma regression of 2.3: do the channel (2 df) and the offer (1 df) have an effect on the spend of the buyers?


The channel has a very clear effect on the spend of the buyers ($F=37.09$ on $(2,\,1{,}735)$ degrees of freedom, $p\approx10^{-16}$); the offer has none ($F=0.04$, $p=0.84$). For a single degree of freedom, $F$ is very close to the square of the Wald statistic (they are exactly equal only in linear regression) and the two tests give almost the same p-value: here we find again the p-value 0.839 of the table in section 2.3.4.

### 2.4.3 The residuals of a GLM

In linear regression, the residual is $y_i-\hat y_i$, and its plot against the fitted value should look like a cloud with no structure. In a GLM, the variance changes with the mean, so the raw residuals $y_i-\hat\mu_i$ are not comparable with one another. We **standardize** them:

- **Pearson residual**: $r_i^P=\dfrac{y_i-\hat\mu_i}{\sqrt{V(\hat\mu_i)}}$ (we divide by the expected standard deviation, up to the factor $\sqrt\phi$). The sum of their squares is the Pearson statistic $X^2$.
- **Deviance residual**: $r_i^D=\mathrm{sign}(y_i-\hat\mu_i)\sqrt{d(y_i,\hat\mu_i)}$. The sum of their squares is the deviance $D$. Their distribution is often closer to normal than that of the Pearson residuals.


The two sums of squares reproduce exactly $X^2=6{,}774.2$ and $D=6{,}293.0$. The standard deviation of the Pearson residuals is **1.84** instead of 1 (it is $\sqrt{\hat\phi}=\sqrt{3.40}$), and 17.5% of them exceed 2 in absolute value, against about 4.6% for a normal distribution: the residuals are far too dispersed, which confirms the overdispersion seen in 2.3.3.

**The problem with discrete data.** For a 0/1 or a count, the Pearson and deviance residuals take **discrete** values: even with the right model, their plot does not look like a normal cloud. We then use the **randomized quantile residuals** of Dunn and Smyth (1996), which have a remarkable property: if the model is correct, they follow **exactly** a standard normal distribution, whatever the family.

> 📐 **Construction.** Let $F_i$ be the cumulative distribution function predicted by the model for observation $i$ (Poisson with mean $\hat\mu_i$, and so on). If $Y_i$ is continuous and the model is correct, $U_i=F_i(Y_i)$ follows a uniform distribution on $[0,1]$ (this is the **probability integral transform**), and $\Phi^{-1}(U_i)$ follows a standard normal distribution ($\Phi$: normal cumulative distribution function). If $Y_i$ is discrete, $F_i(Y_i)$ is not uniform (it takes separate, isolated values); we **randomize**: draw $U_i$ uniformly in the interval $\big[F_i(y_i-1),\,F_i(y_i)\big]$ (the step of the cumulative distribution function at the point $y_i$), then set $r_i=\Phi^{-1}(U_i)$. If the model is correct, $U_i$ is uniform and $r_i\sim\mathcal N(0,1)$.

Let us apply them to our four models: logistic regression, Poisson regression, the negative binomial, Gamma regression. If the model is good, the plot of "theoretical quantiles against observed quantiles" (QQ plot) follows the diagonal.


![QQ plots of the randomized quantile residuals for four models. If the model is correct, the points follow the diagonal. The Poisson model (orange) departs from it clearly; the Gamma model departs from it too, in the lower tail.](figures/ch02-quantile-residuals.png)

Let us read the summary statistics and the QQ plots.

- **Poisson**: standard deviation of the residuals 1.68, 22.8% of residuals beyond $\pm2$ (4.6% expected), a Kolmogorov-Smirnov p-value of zero. The curve is clearly steeper than the diagonal: the residuals are too dispersed, the model underestimates the variability.
- **Negative binomial**: mean 0.004, standard deviation 0.991, 4.5% beyond $\pm2$, $p=0.85$: the residuals are **indistinguishable from a normal distribution**. The family is suitable.
- **Gamma**: standard deviation 0.83 and a p-value of zero. The curve is flat in the lower tail (the residuals do not go below about $-1.6$) and too high at the end of the upper tail. The Gamma model with a coefficient of variation of 1 expects many small amounts, whereas the annual spend of a buyer is worth at least one order, and an order is rarely very small. The predicted **means** are good (we saw this in 2.3.4), but the **shape** of the distribution is wrong: Gamma regression remains valid for estimating the effect of the variables on the mean (it is a quasi-likelihood method), but it should not be used to simulate spending or to compute prediction intervals. Section 2.6 offers a more suitable model.
- **Logistic**: standard deviation 1.009, $p=0.90$. **Careful: this result proves nothing.** For a 0/1 outcome, the randomized quantile residuals are normal as soon as the *average* probability is correct: the model **with no variable at all** also gives perfect residuals (standard deviation 1.008, $p=0.26$). For a binary response, the QQ plot detects nothing; look at the calibration, the Hosmer-Lemeshow test and the binned residuals (2.4.4).

### 2.4.4 Measuring goodness of fit

**Overdispersion.** For a count model, we already have an indicator: Pearson's $X^2/\text{df}$ should be close to 1. For the negative binomial, the variance is $\mu+\alpha\mu^2$; so we compute $X^2$ with that variance.


The ratio is **3.40** for Poisson (well above 1: overdispersion) and **1.04** for the negative binomial: with the right form of variance, the dispersion is correctly described.

**The Hosmer-Lemeshow test for logistic regression.** For individual 0/1 data, we group the customers into classes of predicted probability (ten classes of equal size) and compare, in each class $k$, the observed number of "yes" $O_k$ with the expected number $E_k=\sum_{i\in k}\hat p_i$. The statistic
$$HL=\sum_{k=1}^{g}\frac{(O_k-E_k)^2}{E_k\,(1-\bar p_k)}\ \approx\ \chi^2_{g-2}$$
(where $\bar p_k=E_k/n_k$ is the mean probability of the class) is large if the model is poorly calibrated. It is the formal version of the calibration curve of section 2.2.8.

```text
repurchase model: HL = 6.15 on 8 df, p = 0.631
sessions, linear on the logit : HL = 243.18 on 8 df, p = 0.0000 | AIC = 1960.3
sessions, with quadratic term : HL =  54.33 on 8 df, p = 0.0000 | AIC = 1787.7
```

For the repurchase model, $HL=6.15$ on 8 degrees of freedom ($p=0.63$): nothing points to poor calibration, which confirms our reading of the calibration curve in 2.2.8. For the browsing sessions, on the contrary, the model that is linear on the logit is overwhelmingly rejected ($HL=243$, AIC $=1{,}960.3$). Adding a quadratic term improves things a lot (HL falls to 54.3 and the AIC to 1,787.7, that is, **173 points** less), but the test still rejects: the quadratic model is **not enough** either. A test that rejects says "something is wrong", not "what": let us look at the plot.

**The binned residual plot.** To **see** what the test detects, we group the sessions into duration bins and compare, for each bin, the observed purchase frequency with the one predicted by the linear model.


![Observed purchase frequency by session duration bin (points), model linear on the logit (orange) and model with a quadratic term (blue). The linear model misses the hump; the quadratic term captures it better, but not perfectly.](figures/ch02-binned-residuals.png)

The linear model (orange) predicts a purchase probability that **decreases** with duration, whereas the observed frequencies rise until about 10 minutes and then come back down: it predicts 0.63 for 2-minute sessions (observed: 0.19) and 0.44 around 10 minutes (observed: 0.74). The binned residuals draw a clear structure (negative, then positive, then negative): this is the signature of a **wrong choice of functional form**. The quadratic term (blue) captures the hump, but not perfectly: it underestimates the top (0.60 predicted, 0.74 observed at 10 minutes) and goes too low in the tail (0.001 predicted against 0.019 observed beyond 22 minutes). A parabola on the logit falls too fast: we need a more flexible shape, that of generalized additive models (section 2.5).

### 2.4.5 Comparing non-nested models: AIC and BIC

The likelihood ratio test is valid only for nested models. To compare arbitrary models (for example Poisson and negative binomial, or two different sets of variables), we use **information criteria**, which penalize the likelihood by the number of parameters $k$:
$$\mathrm{AIC}=-2\ell+2k,\qquad \mathrm{BIC}=-2\ell+k\log n.$$
The **smaller** the value, the better. The BIC penalizes complexity more heavily as soon as $n>7$, and leads to more parsimonious models. They measure only the *relative* quality of the models compared: the best of a list of bad models is still a bad model (hence the importance of the residuals).

```text
                           model  parameters  deviance    AIC    BIC  ΔAIC  ΔBIC
                     no variable           1    2771.9 2773.9 2779.5  57.8  30.6
                         + offer           2    2742.1 2746.1 2757.3  30.1   8.5
                   + offer + age           3    2728.6 2734.6 2751.4  18.5   2.5
         + offer + age + channel           5    2710.8 2720.8 2748.8   4.8   0.0
+ offer × channel (interactions)           7    2702.1 2716.1 2755.3   0.0   6.4

likelihood ratio test for the 2 interactions: difference in deviance = 8.77, p = 0.012
```

The AIC decreases with each variable added (from $\Delta=57.8$ for the model with no variable down to 0 for the model with interactions) and **therefore selects the most complex model**. The BIC, which is stricter, is lowest for the model **without interactions** (the one with interactions has $\Delta\mathrm{BIC}=6.4$). The likelihood ratio test gives $p=0.012$ for the two interactions. This is a borderline case where the criteria disagree. What should we do? An interaction that we had **not planned** and that is "significant" only at $p=0.012$ is typically a result to view with suspicion (Volume I, section 3.5.5: when you test many effects, a few look significant by chance); we prefer to keep the simpler model, which is easier to explain, unless there is a business reason to expect an interaction. We will see, in "the truth revealed" of the summary, how things really stood.

### 2.4.6 Influential observations

One observation can weigh disproportionately on the fit: through its **leverage** (its explanatory variables are extreme) and through its **residual** (the model predicts it badly). **Cook's distance** combines the two and measures how much the coefficients would move if we removed that observation.


The mean leverage is exactly $p/n=5/2{,}000=0.0025$ (this is always the case), and the maximum leverage 0.0076, about three times the mean: no customer is extreme in their variables. The maximum Cook's distance is only 0.0023, barely above the usual threshold $4/n=0.002$ (which three customers exceed): values of the order of a thousandth are no cause for concern. The most influential customer (68 years old, acquired in the shop, without the offer) had a predicted probability of 38.6% of buying again, and they did: a high age, close to the end of the age range, and a slightly surprising outcome, but nothing absurd; judging by their Cook's distance, removing them would move the coefficients only very slightly.

### 2.4.7 A four-step approach

> 🧭 **The checklist for checking a GLM.**
> 1. **Are the family and the link suitable?** Randomized quantile residuals (QQ plot); $X^2/\text{df}$ for overdispersion; histogram of the observations.
> 2. **Is the shape of each effect right?** Residuals (or observed frequencies) against each explanatory variable, in bins; Hosmer-Lemeshow for calibration; add a quadratic term or a GAM (2.5) if there is curvature.
> 3. **Are there influential observations?** Leverage, Cook's distance; refit without the suspect observations to see whether the conclusions change.
> 4. **Is the model useful?** Pseudo-$R^2$, AUC or prediction error, **on test data**; comparison with a simple reference model.

> 📒 **Practice.** Workbook, chapter 2: application 2.6, exercises 2.5, 2.9 and 2.10.

> ✅ **Key takeaways**
> - The **deviance** $D=2\phi(\ell_{\text{sat}}-\ell)$ is the GLM equivalent of the residual sum of squares. The **likelihood ratio** (difference in deviance between nested models) is the reference test; with an estimated dispersion, use an $F$ test.
> - **Pearson and deviance residuals** are useful for counts; for discrete data, prefer **randomized quantile residuals**: normal if the model is right.
> - For individual 0/1 data, the deviance is **not** a goodness-of-fit test; use calibration and the Hosmer-Lemeshow test.
> - **AIC / BIC** compare arbitrary models (smaller = better), but say nothing about absolute quality.
> - Always check: **dispersion**, **shape of the effects**, **influential observations**, **out-of-sample performance**.


## 2.5 ➕ Going further: generalized additive models (GAMs)

> 🧭 **Optional section.** It is a natural extension of 2.4: you will see how to *fix* a model whose functional form is wrong, without guessing the right formula. You can go straight to 2.6.

> 💡 **Intuition.** In a GLM, each continuous variable acts **linearly** on the predictor: $\eta=\beta_0+\beta_1x_1+\dots$. In 2.4, we saw that this can be wrong: the purchase probability of a browsing session **rises and then falls** with its duration, and neither the line nor the parabola was enough. A **generalized additive model** (GAM) replaces each linear term $\beta_jx_j$ with an **unknown smooth function** $f_j(x_j)$, which the data draw by themselves:
> $$g(\mu_i)=\beta_0+f_1(x_{i1})+f_2(x_{i2})+\dots$$
> We keep **additivity** (the effects of the variables add up, so they remain easy to read one at a time) and we give up **linearity**.

### 2.5.1 The problem

Let us go back to the 1,500 sessions of the file `data/ch02-sessions.csv` (simulated, seed 252): for each session, its duration in minutes and a purchase indicator. We know the truth (that is the strength of simulated data):
$$\operatorname{logit}P(\text{purchase})=-1.8+3\,e^{-((d-10)/5)^2}-0.04\,d,$$
where $d$ is the duration: a "hump" around 10 minutes (too short, the visitor has not looked enough; too long, they are lost), on top of a slightly decreasing slope. Let us see whether we can recover it **without knowing this formula**.

### 2.5.2 Basis functions: smoothing as a regression

The idea is to write the unknown function as a combination of known **basis functions**, $f(x)=\sum_{k=1}^K\gamma_kB_k(x)$. Once the $B_k$ are chosen, $f$ is **linear in the parameters $\gamma_k$**: we are back to a GLM, with the $B_k(x)$ as explanatory variables.

**The smallest example: the "hat" basis.** Place **knots** at $0,10,20,30$ minutes. The function $B_k(x)=\max\big(0,\,1-|x-t_k|/10\big)$ equals 1 at the knot $t_k$ and decreases linearly to 0 at the neighboring knots. With the coefficients $\gamma=(-1.8,\ 1.0,\ -1.2,\ -2.8)$, the function $f$ is the **broken line** that passes through these values at the knots. Let us compute it at 5 and at 14 minutes: at $x=5$, only $B_0$ and $B_1$ are nonzero (weights 0.5 and 0.5), so $f(5)=0.5\times(-1.8)+0.5\times1.0=-0.4$; at $x=14$, $B_1=0.6$ and $B_2=0.4$, so $f(14)=0.6\times1.0+0.4\times(-1.2)=0.12$.


A program (workbook, application 2.7) confirms our two hand calculations: $f(5)=-0.400$ and $f(14)=0.120$. At 10 minutes (a knot), only one weight is nonzero (equal to 1) and $f(10)=\gamma_1=1.0$; at 25 minutes, the weights are 0.5 and 0.5 on the last two knots, hence $f(25)=-2.0$. The curve $f$ is the broken line joining the points $(0,\,-1.8)$, $(10,\,1.0)$, $(20,\,-1.2)$, $(30,\,-2.8)$: estimating the $\gamma_k$ by maximum likelihood amounts to *drawing* this curve from the data.

The "hat" basis gives angular curves. To get **smooth** curves, we replace the triangles with polynomials of degree 3 joined at the knots: **cubic B-splines**. Their principle is the same (each one is nonzero only on a small interval, which makes the computation stable), and `patsy` provides them through `bs(x, df=...)`. The number of basis functions (`df`) controls the **flexibility**: few functions give a rigid curve, many functions a very flexible one. Let us fit a logistic regression on bases of 3, 6 and 15 functions, without a penalty, and compare them with the truth.

```text
                     model  parameters       AIC  root mean squared error vs truth
                    linear           2 1960.2911                            0.1962
                 quadratic           3 1787.7267                            0.0776
 spline, 3 basis functions           4 1739.8372                            0.0630
 spline, 6 basis functions           7 1703.4622                            0.0306
spline, 15 basis functions          16 1708.0771                            0.0491
```

The "root mean squared error vs truth" is the typical gap (in probability) between the predicted probability and the true probability over the 1,500 sessions: a figure we can compute only because the data are simulated. The line is very far off (0.196, AIC 1,960.3); the parabola makes progress (0.078, AIC 1,787.7); the spline with 3 basis functions (a polynomial of degree 3) does better (0.063, AIC 1,739.8). **The spline with 6 basis functions is the best** (error 0.031, AIC 1,703.5). With 15 functions, the AIC goes back up (1,708.1) and, above all, **the error against the truth goes back up too** (0.049): more flexibility is not always better, the curve starts to follow the noise. This is the bias–variance trade-off in action.

### 2.5.3 Penalization: a lot of flexibility, but disciplined

Choosing the number of basis functions is a **bias–variance** trade-off (Volume I, section 3.2.2): too few and the curve is biased, too many and it follows the noise. Rather than choosing *exactly* the right number, GAMs use a more elegant idea: take **many** functions, but **penalize the curvature**. We maximize
$$\ell(\gamma)-\frac{\lambda}{2}\int f''(x)^2\,dx=\ell(\gamma)-\frac{\lambda}{2}\,\gamma^\top S\,\gamma,$$
where $\ell$ is the log-likelihood, $f''$ the second derivative of $f$ (its curvature), and $S$ a known matrix that depends only on the basis. The parameter $\lambda\ge0$ sets the trade-off:

- $\lambda=0$: no penalty, the curve is free to zigzag (like the 15 functions above);
- $\lambda\to\infty$: curvature is forbidden, the curve becomes a **straight line** (a line has a zero second derivative): we are back to the ordinary GLM;
- in between: smoothing adapted to the data.

The IRLS update (2.1.5) becomes $\hat\gamma=(X^\top WX+\lambda S)^{-1}X^\top Wz$: the same weighted regressions, with one extra term. The real complexity of the curve is then measured by its **effective degrees of freedom** (edf), the trace of the matrix that turns the observations into fitted values: from 1 (a line) to $K$ (no penalty). We choose $\lambda$ by optimizing a criterion (AIC, generalized cross-validation, REML). With `statsmodels`, we sweep a grid of values of $\lambda$ (`alpha`) and keep the lowest AIC.

```text
 alpha (lambda)  edf of the smooth       AIC  root mean squared error vs truth
           0.01            10.9622 1709.0463                            0.0347
           0.10            10.6634 1708.4685                            0.0343
           1.00             9.2056 1705.9029                            0.0325
          10.00             6.5311 1702.7064                            0.0269
          30.00             5.1937 1704.1220                            0.0264
         100.00             3.8272 1711.9038                            0.0380
        1000.00             1.9769 1773.7390                            0.0995
       10000.00             1.2678 1900.7931                            0.1715

alpha selected (lowest AIC): 10.0 | edf of the smooth = 6.53
```

With the selected value ($\lambda=10$), the fit takes three lines:

```python
basis = BSplines(sessions[["duration_min"]], df=[12], degree=[3])      # 12 basis functions: generous, the penalty will sort them out
gam = GLMGam(sessions["purchase"], exog=np.ones((len(sessions), 1)), smoother=basis, alpha=10, family=sm.families.Binomial()).fit()
print(f"effective degrees of freedom of the smooth: {gam.edf.sum() - 1:.2f}")
```
<!--output-->
```text
effective degrees of freedom of the smooth: 6.53
```

When the penalty $\lambda$ increases, the effective degrees of freedom decrease from 11.0 (almost all of the 12 basis functions, with hardly any constraint at $\lambda=0.01$) to 1.27 (almost a line, at $\lambda=10{,}000$). The AIC is lowest for $\lambda=10$: **6.53 effective degrees of freedom**, AIC $=1{,}702.7$. This is better than the best unpenalized spline (6 functions: AIC 1,703.5), and above all we did not have to choose a number of basis functions: we took a generous basis and let the penalty decide. The error against the truth is 0.027 (the lowest value in the table, 0.026, is obtained for $\lambda=30$: the AIC and the "true" error do not coincide perfectly, but they choose neighboring values).

Does the Hosmer-Lemeshow test of section 2.4.4 still say that the model is bad?

```text
linear        : HL =  243.18 on 8 df, p = 0.0000
quadratic     : HL =   54.33 on 8 df, p = 0.0000
penalized GAM : HL =    6.29 on 8 df, p = 0.6146
```

The Hosmer-Lemeshow test, which rejected the line ($HL=243$) and even the parabola ($HL=54.3$), **no longer rejects the GAM**: $HL=6.29$ on 8 degrees of freedom, $p=0.61$. The model now captures the shape of the relationship.

Let us draw it all: on the left, the unpenalized bases of 3, 6 and 15 functions; on the right, the penalized GAM, compared with the truth.


![Purchase probability as a function of session duration. Points: observed frequencies per bin; dotted line: the true curve. Left, splines without a penalty, with increasing flexibility; right, the penalized GAM.](figures/ch02-gam-sessions.png)

**On the left**, the three bases without a penalty. The spline with 3 functions (orange) is too rigid: it underestimates the top and collapses towards 0 on the left. The one with 6 functions (blue) follows the points well. The one with 15 functions (violet) is "jittery": it oscillates between 3 and 6 minutes and blows up at both edges (it predicts 0.67 for a one-minute session, when the true value is about 0.15). **On the right**, the penalized GAM (green, 6.5 effective degrees of freedom) reproduces the truth (dotted) almost exactly: the top near 10 minutes, the decrease, and the long tail. One flaw remains: the curve **goes back up** on the right, at 35 minutes (0.135 predicted, 0.039 in reality). This is an **edge effect**: only 10 sessions out of 1,500 last more than 30 minutes, so the curve is barely constrained there (the same phenomenon shows on the left, where only 33 sessions last less than 3 minutes). Smooth curves are not very reliable at the ends of the data.

### 2.5.4 GAMs with R and `mgcv`

The R package **`mgcv`** (Simon Wood) is the reference for GAMs: it chooses $\lambda$ automatically by REML, and gives **confidence intervals** and tests on the smooth terms. The same model is written in one line: `gam(purchase ~ s(duration_min), ...)`, with the options `family = binomial` and `method = "REML"`.


![The same GAM fitted with mgcv (REML): estimated curve, 95% confidence band and true curve (dotted).](figures/ch02-gam-mgcv.png)

`mgcv` chooses $\lambda$ by REML and obtains **6.5 effective degrees of freedom**, the same complexity as our AIC sweep (6.53): two different methods lead to the same curve. The test on the smooth term is clear-cut ($\chi^2=243.6$, $p<2\cdot10^{-16}$): the session duration has an effect. The model explains 17.5% of the deviance. The 95% confidence band is **narrow around the top** (where there are many observations) and **very wide at the ends**: from about 0.11 to 0.50 at one minute, and up to more than 0.6 at 35 minutes, which honestly reflects the lack of data (see 2.5.3, edge effect). The true curve stays inside the band **at each of the 200 points of the grid** (the share is 1).

### 2.5.5 A GAM with several terms: the age of the customers

A GAM can also be used to **check** a linearity assumption. In the repurchase model of 2.2, the effect of age was assumed to be linear on the logit. Let us set it free with `s(age)`, and compare with the linear model (approximate likelihood ratio test).


The smooth term `s(age)` uses 1.58 effective degrees of freedom: an almost straight curve (a line would correspond to 1). The test on the smooth term ($p=0.001$) says only that age has an effect, not that the effect is nonlinear. The question of linearity is settled by comparing the two models: going from the linear model to the smooth one reduces the deviance by only 1.41 for 1.36 extra degrees of freedom ($p=0.33$), and the AIC prefers the linear model (2,720.8 against 2,721.4). **Nothing suggests that the effect of age is nonlinear**: the linearity assumption made in 2.2 is reasonable.

### 2.5.6 The pitfalls of GAMs

- **Too much flexibility.** Without a penalty (or with too weak a penalty), the curve hugs the noise: we get meaningless bumps. Always check that the effective degrees of freedom are reasonable, look at the confidence band, and beware of curves that oscillate.
- **Extrapolation.** A spline is reliable only within the **range of the data**: outside it, nothing constrains it. (This is in fact why `statsmodels` refuses to predict outside the observed range.)
- **Centered effects.** Each smooth curve is defined **up to a constant** (the constant is in the intercept): read its *shape*, not its absolute level.
- **Interactions.** An additive GAM contains no interaction between variables; they are added explicitly (smooth surfaces in two variables, `te()` or `ti()` in `mgcv`).
- **Concurvity.** This is the nonlinear analogue of collinearity: if one variable is a smooth function of another, the two curves can no longer be separated.

> 📒 **Practice.** Workbook, chapter 2: application 2.7, exercise 2.12.

> ✅ **Key takeaways**
> - A GAM replaces $\beta_jx_j$ with a smooth function $f_j(x_j)$: $g(\mu)=\beta_0+\sum_jf_j(x_j)$. We keep additivity (reading one variable at a time) and the family/link of GLMs.
> - A smooth curve is written on a **basis of functions** (B-splines): it is a regression on constructed variables.
> - The **curvature penalty** $\lambda\gamma^\top S\gamma$ controls the flexibility (from the straight line, $\lambda\to\infty$, to the unconstrained curve, $\lambda=0$). The real complexity is read in the **effective degrees of freedom**.
> - GAMs detect shapes that a line or a parabola miss, and make it possible to **test the linearity** of an effect.
> - Be careful: overfitting, extrapolation, interpretation up to a constant.


## 2.6 ➕ Going further: excess zeros, overdispersion and the Tweedie distribution

> 🧭 **Optional section.** It deals with a very common case in insurance, sales and health care: variables that are **positive with a clump of zeros** (no order, no claim, no spend). It builds on sections 2.3 and 2.4.

> 💡 **Intuition.** Among our 2,000 customers, 13% placed no order in the year, and so spent \$0. These zeros raise two questions of a different nature. *For a count* (number of orders): are there **too many** zeros for the chosen distribution? Are there "structurally" inactive customers, who will never order, mixed with active customers who may also land on zero by chance? *For an amount* (annual spend): how do we model a variable that is **zero with a positive probability**, and **continuous and positive** otherwise? The Gamma distribution cannot take the value 0; the normal distribution makes no sense. There are two kinds of answers: **split** the problem in two (two-part models) or treat it in one go with a suitable distribution (**Tweedie**).

### 2.6.1 Models for excess zeros: ZIP and the hurdle model

**The zero-inflated Poisson model (ZIP).** We assume that each customer belongs, with probability $\pi$, to a "dormant" group that always gives zero, and with probability $1-\pi$ to an active group whose number of orders follows a Poisson distribution with mean $\mu$. A zero can therefore come from either group:
$$P(Y=0)=\pi+(1-\pi)e^{-\mu},\qquad P(Y=k)=(1-\pi)\,\frac{e^{-\mu}\mu^k}{k!}\quad(k\ge1).$$

> 📐 **Mean and variance.** $E[Y]=(1-\pi)\mu$ and $E[Y^2]=(1-\pi)(\mu+\mu^2)$, so
> $$\mathrm{Var}(Y)=(1-\pi)(\mu+\mu^2)-(1-\pi)^2\mu^2=(1-\pi)\,\mu\,(1+\pi\mu).$$
> The ratio $\mathrm{Var}/E=1+\pi\mu\ge1$: zero inflation **produces overdispersion**. That is why it is so easy to confuse the two phenomena.

**Worked by hand.** With $\pi=0.2$ and $\mu=3$: $P(Y=0)=0.2+0.8\,e^{-3}=0.2+0.8\times0.0498=0.2398$. A Poisson(3) alone would have only 0.0498 of zeros: this is nearly five times more. The mean is $0.8\times3=2.4$ and the variance $0.8\times3\times(1+0.2\times3)=3.84$: the variance/mean ratio is $1.6$.

**The hurdle model.** It splits the problem into two steps: a logistic regression for "zero or not", then, *given* that the result is positive, a **zero-truncated** distribution for the value (truncated Poisson, or truncated negative binomial). In a hurdle model, **all** the zeros come from the first step; in a ZIP, they come from both groups. The choice is a question of **mechanism**: are the zeros a separate state (dormant customers) or simply the lower tail of the same behavior?

First, let us check the ZIP formula by simulation.


The simulation confirms the formulas: 24.07% of zeros (theory: 23.98%), mean 2.398 (2.400), variance 3.836 (3.840). The variance/mean ratio is 1.600, which is indeed $1+\pi\mu=1+0.2\times3$: a dataset containing *no* heterogeneity of rates at all, only dormant customers, would already look overdispersed. For comparison, a Poisson(3) distribution would have only 4.98% of zeros.

### 2.6.2 Do our counts have "too many" zeros?

In 2.3.3 we found that the negative binomial already reproduces the 13% of zeros. Does a zero-inflated model add anything more? Let us compare four models on `orders_per_year`: Poisson, ZIP, negative binomial, ZINB (zero-inflated negative binomial). For the "inflation" part, we take a constant probability $\pi$.

```text
            model  parameters  log-likelihood        AIC  estimated pi
          Poisson           4      -5853.0778 11714.1557        0.0000
              ZIP           5      -5536.1403 11082.2806        0.1181
negative binomial           5      -4878.4227  9766.8453        0.0000
             ZINB           6      -4878.4227  9768.8453        0.0000

observed share of zeros: 0.13
alpha (NB) = 0.584 | alpha (ZINB) = 0.584
```

Let us read the table. The ZIP greatly improves on the AIC of Poisson (11,082.3 against 11,714.2, or 632 points) by estimating $\hat\pi=0.118$: if we stopped there, we would conclude that 12% of customers are "dormant". But the **plain negative binomial** does far better (AIC 9,766.8), and the **ZINB** adds nothing: its log-likelihood is *identical* to that of the negative binomial ($-4{,}878.42$), its estimated inflation probability is zero, and its AIC is 2 higher (one useless extra parameter). The $\hat\alpha$ is the same (0.584). **Conclusion: there is no excess of zeros in our counts**; the 13% of zeros are the lower end of an overdispersed distribution. The 11.8% "inflation" of the ZIP was an artifact: the ZIP was trying to absorb, through a mixture, the overdispersion that only the negative binomial represents well.

> 💡 **Do not jump to "inflation".** An excess of zeros relative to Poisson is the usual sign of **overdispersion**, and a negative binomial often absorbs it on its own. A ZIP/ZINB model is justified when you have a **business reason** (there is a group that cannot buy) *and* a clear gain in fit (AIC) over the plain negative binomial.

Now a case where the inflation is **real**. We simulate (seed 27) 1,500 accounts of which **25% are dormant** (always zero orders); the others order according to a Poisson distribution whose mean increases with an engagement score $x$.


Here, with 31.6% of zeros observed (23.0% of the accounts are truly dormant, because the draw gave 23% and not exactly 25%), the ranking changes: Poisson is still last (AIC 5,786.0), but this time the negative binomial (5,505.3) is beaten by the **ZIP, which is clearly better** (5,292.1). The ZIP recovers the proportion of dormant accounts ($\hat\pi=0.233$ for 0.230 actually simulated) and the count coefficients ($0.871$ and $0.418$ for $0.9$ and $0.4$). The negative binomial gives a constant of 0.606: it does not estimate the rate of the active accounts, but the mean over **all** accounts, dormant ones included, about $\log(0.77)+0.9\approx0.64$, and its $\hat\alpha=0.448$ corresponds to nothing real (there is no heterogeneity of rates: there are dormant accounts). The moral: the right model depends on the **mechanism** that produced the zeros, not just on how many there are.

### 2.6.3 An amount with zeros: the Tweedie distribution

Back to `annual_spend`: positive, skewed, with 13% of exact zeros. The key here is to ask **how the year's spend is built**: a customer places a random number $N$ of orders, each for a random amount $X_i>0$, and the spend is the **sum**
$$Y=X_1+X_2+\dots+X_N\quad(Y=0\text{ if }N=0).$$
This is a **random sum**, or *compound Poisson distribution*. If $N$ follows a Poisson distribution with parameter $\lambda$ and the $X_i$ a Gamma distribution (with shape $\alpha$ and scale $\theta$), we get a distribution with a **mass at zero** and a density on $(0,\infty)$: this is the **Tweedie distribution**, with remarkable properties.

> 📐 **Properties of the compound Poisson-Gamma distribution.**
> - $P(Y=0)=P(N=0)=e^{-\lambda}$.
> - $E[Y]=\lambda\alpha\theta$ (Wald's formula: mean number of terms $\times$ mean of one term) and $\mathrm{Var}(Y)=\lambda\,E[X^2]=\lambda\,\alpha(\alpha+1)\theta^2$.
> - Let us reparameterize with the mean $\mu$, a dispersion parameter $\phi$ and a **power** $p=\dfrac{\alpha+2}{\alpha+1}\in(1,2)$, setting $\lambda=\dfrac{\mu^{2-p}}{\phi(2-p)}$, $\ \alpha=\dfrac{2-p}{p-1}$, $\ \theta=\phi(p-1)\mu^{p-1}$. We check that $\lambda\alpha\theta=\mu$ and, since $\alpha+1=\frac1{p-1}$, that $\mathrm{Var}(Y)=\mu(\alpha+1)\theta=\phi\,\mu^p$.
>
> In other words, the Tweedie distribution is an **exponential family** with variance function $V(\mu)=\mu^p$, where $1<p<2$: it interpolates between Poisson ($p=1$) and Gamma ($p=2$), the two cases of the table in 2.3.5. And its probability of zero is $P(Y=0)=\exp\!\big(-\mu^{2-p}/(\phi(2-p))\big)$: **the larger the mean, the fewer zeros**.

Let us check these formulas by simulation (seed 28), for two values of the mean, with $p=1.5$ and $\phi=20$. To generate $Y$, we draw $N$, then use the fact that, given $N=n>0$, the sum of $n$ Gamma(α, θ) variables is a Gamma($n\alpha$, θ).


For $\mu=50$: $\lambda=0.707$ orders on average, $\alpha=1$ (the amounts are exponential), $\theta=70.7$; the simulated proportion of zeros is 49.2% for 49.3% expected ($e^{-\lambda}$), the mean 49.98 and the variance 7,048 for $\phi\mu^p=7{,}071$. For $\mu=200$: 24.3% of zeros for 24.3% expected, mean 200.04, variance 56,395 for 56,569. The formulas are therefore verified. Notice the last property in passing: when the mean goes from 50 to 200, the proportion of zeros **falls from 49% to 24%**: big customers are less often at zero.

**Estimating the power $p$.** The parameter $p$ is not known: we choose it by maximum likelihood (compute the log-likelihood for several values of $p$ and keep the best). The Tweedie density is an infinite series, but the R package `mgcv` computes it accurately and estimates $p$: we use it here. (The `Tweedie` family of `statsmodels` fits the coefficients very well for a fixed $p$; but its log-likelihood is approximate, which makes it unreliable for comparing values of $p$.)


The log-likelihood is highest at $p=1.45$ ($-12{,}299.8$); it drops by 4.7 units at $p=1.4$ and by 6.2 at $p=1.5$, then much more further away (by 192 units at $p=1.2$ and 380 at $p=1.8$): the power is well determined. `tw()` estimates it at $\hat p=1.447$, with $\hat\phi=19.78$: the variance of spend is about $19.8\,\mu^{1.447}$, between that of Poisson ($p=1$) and that of Gamma ($p=2$). The coefficients read as multiplicative effects on the **mean spend of all customers** (zeros included): Social, $e^{-0.555}=0.57$ (43% less spend than the shop, against $-39\%$ among buyers only in 2.3.4: the effect is stronger because it also includes a lower probability of buying); Website, $e^{-0.151}=0.86$; age, $+0.8\%$ per year; offer, no detectable effect ($p=0.74$).

The check on the last line is instructive: the Tweedie model predicts **15.3% of zeros**, whereas we observe **13.0%**. The gap is modest, but it comes from the approximate nature of the model (pitfall 4 below): the true number of orders is overdispersed, not simply Poisson.

### 2.6.4 An alternative: the two-part model

Instead of a single distribution, we can break down $E[Y\mid x]=P(Y>0\mid x)\times E[Y\mid Y>0,x]$ and model each factor separately: a **logistic** regression for whether the customer buys, then a **Gamma** regression (log link) for the amount spent by the buyers. This is the hurdle model applied to a continuous variable. Let us compare it with Tweedie on what matters: the predicted mean spend, by channel and by tenth of predicted spend.


The Tweedie model can be fitted with `statsmodels`, at the fixed power $p=1.45$; its coefficients are those of a log-link regression on the mean spend of all customers:

```python
tw = smf.glm("annual_spend ~ age + channel + welcome_offer", customers,
             family=sm.families.Tweedie(var_power=1.45, link=sm.families.links.Log())).fit(scale="X2")
print(tw.params.round(4))
```
<!--output-->
```text
Intercept             5.4729
channel[T.Social]    -0.5553
channel[T.Website]   -0.1510
age                   0.0081
welcome_offer        -0.0142
dtype: float64
```

The `statsmodels` coefficients at $p=1.45$ (5.4729; $-0.5553$; $-0.151$; 0.0081; $-0.0142$) match those of `mgcv` to three or four decimals: two programs, one and the same model. As for the **comparison**: the predicted means by channel are almost identical for the two approaches, and very close to what is observed (shop: 316.7 for Tweedie, 317.2 for two-part, 316.3 observed; Social 182.8, 183.0 and 182.5; website 272.3, 271.7 and 272.9), and both reproduce the overall mean (\$247.0). By tenth of predicted spend, the mean absolute gap to the observed values is \$16.3 (Tweedie) and \$16.5 (two-part): indistinguishable. The gaps tenth by tenth (for example 205 observed against 244 predicted in the fifth tenth) are of the order of the sampling error of a mean over 200 customers (about $297/\sqrt{200}\approx21$ dollars). **The only clear difference** is the predicted share of zeros: the two-part model recovers the 13.0% exactly (this is guaranteed by construction: logistic regression with an intercept reproduces the observed proportion), whereas Tweedie predicts 15.3%. So the choice rests on criteria other than the fit of the mean: Tweedie is more parsimonious (a single model); the two-part model lets us separate what drives the decision to buy from what drives the amount.

### 2.6.5 How do you choose?

| Situation | Model | Why |
|---|---|---|
| count, a few more zeros than Poisson | **negative binomial** | overdispersion often explains the zeros |
| count with a group that "cannot" | **ZIP / ZINB** | the zeros have two origins (dormant group, chance) |
| count where the zeros are a separate state | **hurdle** | a "zero or not" step, then a truncated distribution |
| amount $\ge0$, a sum of small amounts (claims, purchases) | **Tweedie** ($1<p<2$) | a single model, a single mean, a "random sum" structure |
| amount $\ge0$ with a large share of zeros and a distinct mechanism | **two-part** (logistic + Gamma) | flexibility: each part has its own variables |

> ⚠️ **The pitfalls.** (1) The effects of a **two-part** model are read in two steps (probability of buying, then amount); those of Tweedie concern the **overall mean**: these are not the same questions. (2) In a ZIP, the variables of the "inflation" part and those of the "count" part can differ, but their effects are hard to separate: be careful with small datasets. (3) Always check the **share of zeros predicted** by the model against the observed share: it is a simple and very revealing check. (4) The Tweedie distribution assumes a "random sum" mechanism with a constant shape: if the count itself is overdispersed, it is only an approximation.

> 📒 **Practice.** Workbook, chapter 2: application 2.8, exercises 2.13 and 2.14.

> ✅ **Key takeaways**
> - An excess of zeros relative to Poisson is the usual sign of **overdispersion**: try the **negative binomial** before a zero-inflated model. A ZIP is justified by a mechanism (a dormant group) *and* a gain in AIC.
> - A ZIP mixes an "always zero" group (probability $\pi$) and a Poisson; it produces overdispersion $\mathrm{Var}/E=1+\pi\mu$. A hurdle model separates "zero or not" from a truncated distribution.
> - The **Tweedie** distribution ($1<p<2$) is the Poisson-Gamma random sum: mass at 0 (probability $e^{-\lambda}$), variance $\phi\mu^p$, mean modeled with a log link. Estimate $p$ by likelihood.
> - The **two-part model** (logistic $\times$ Gamma) is the flexible solution.
> - Always check the **predicted share of zeros**.


## Chapter 2 summary

You can now:

- **recognize** the situations where linear regression is not suitable (0/1, counts, positive amounts with zeros) and formulate a **GLM**: a **distribution** from the exponential family, a **linear predictor**, a **link**;
- **prove** that, for the exponential family, $E[Y]=b'(\theta)$ and $\mathrm{Var}(Y)=\phi\,V(\mu)$, and **estimate** a GLM by maximum likelihood with the **IRLS** algorithm, whose calculation you followed by hand;
- **interpret** a logistic regression (odds, odds ratios, predicted probabilities, marginal effects, ROC, AUC, calibration), without confusing the odds ratio with the relative risk;
- **model** counts (Poisson, an offset for exposure, the negative binomial in case of **overdispersion**) and positive amounts (Gamma with a log link, which models the mean);
- **check** a model: deviance, likelihood ratio, AIC/BIC, Pearson residuals and **randomized quantile residuals**, Hosmer-Lemeshow test, calibration, influential observations;
- (optionally) **relax** an effect with a **GAM**, and deal with **excess zeros** (ZIP, hurdle, **Tweedie**, two-part model).

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.9 and fourteen solved exercises (2.1 to 2.14).

Chapter 3 moves from modeling **one** variable to modeling **several variables at once**: multivariate analysis (PCA, factor analysis, clustering) looks for the hidden structure in a large table of correlated variables. Chapter 4 will then deal with data ordered in time (time series), and the closing project of the volume will bring generalized linear models and time series together in a complete study.

### The truth revealed

Our data are simulated: we know the parameters that produced them. It is time to set them against the estimates of the chapter. The table compares, for each model, the estimate, its standard error, the **true value** (that of the simulation program, `build/shop_data2.py`) and the gap expressed in standard errors. The three models are those of the chapter: the logistic model of repurchase, the negative binomial of the number of orders, the Tweedie model of the mean spend of all customers (the full calculations are in the workbook, application 2.9).


| Model | Parameter | Estimate | Standard error | Truth | Gap (in standard errors) |
|---|---|---:|---:|---:|---:|
| repurchase (logit) | welcome offer | 0.493 | 0.091 | 0.550 | −0.62 |
| repurchase (logit) | age | −0.015 | 0.004 | −0.015 | −0.11 |
| repurchase (logit) | Social channel | −0.463 | 0.116 | −0.300 | −1.41 |
| repurchase (logit) | Website channel | −0.168 | 0.120 | −0.300 | +1.11 |
| orders (log of the mean) | welcome offer | −0.016 | 0.041 | 0.000 | −0.38 |
| orders (log of the mean) | age | −0.001 | 0.002 | −0.005 | +1.94 |
| orders (log of the mean) | Social channel | −0.176 | 0.052 | −0.050 | −2.43 |
| orders (log of the mean) | Website channel | 0.015 | 0.053 | 0.100 | −1.60 |
| spend (log of the mean) | welcome offer | −0.014 | 0.051 | 0.000 | −0.28 |
| spend (log of the mean) | age | 0.008 | 0.002 | 0.003 | +2.11 |
| spend (log of the mean) | Social channel | −0.555 | 0.064 | −0.390 | −2.57 |
| spend (log of the mean) | Website channel | −0.151 | 0.064 | −0.070 | −1.27 |

To judge the gaps on the number of orders, let us also compare, by channel, the mean **expected** under the programmed truth with the observed mean:

| Channel | Customers | Expected orders | Observed orders | Gap (in standard errors of the mean) |
|---|---:|---:|---:|---:|
| Shop | 504 | 3.818 | 4.137 | +1.93 |
| Social | 816 | 3.620 | 3.464 | −1.29 |
| Website | 680 | 4.219 | 4.197 | −0.15 |

Here is the verdict, with nothing hidden.

**What is recovered.** In the **repurchase** model, all the estimates are within 1.5 standard errors of the truth. The coefficient of the offer (0.493 for 0.55) is slightly **attenuated**: the latent factors of taste for the products and sensitivity to service, which really do influence repurchase, are not in this model, and omitting a variable that explains the outcome attenuates, in a logistic model, the coefficients of the other variables (this is the non-collapsibility seen in 2.2.7; an approximate calculation gives a factor close to 0.93, that is, about 0.51, compatible with 0.493). As programmed, the offer has **no effect** on the number of orders ($-0.016$, $z=-0.38$) or on spend ($-0.014$, $z=-0.28$), and the city plays no role (workbook, exercise 2.10). The program contains no interaction between the offer and the channel either: the one that the AIC selected in 2.4.5 ($p=0.012$) was a false positive, and we were right to be suspicious of it. The overdispersion parameter $\hat\alpha=0.584$ (interval from 0.528 to 0.639) **excludes** the value 0.5 programmed for the heterogeneity of the Gamma distribution, but this is not a mistake of the model: the total heterogeneity also includes that created by the two omitted latent factors, and the calculation on the last line gives $(1+0.5)\times\exp(0.0716)-1=0.611$, **inside** the estimated interval.

**What is off, and why.** Four of the twelve gaps are around or above two standard errors: the effect of the Social channel on the number of orders ($-0.176$ for $-0.05$, $z=-2.4$) and on spend ($-0.555$ for $-0.39$, $z=-2.6$), and the effect of age on spend ($z=2.1$) and on orders ($z=1.9$). These gaps are **not independent**: the second table above (expected and observed orders by channel) shows that, in this sample, the customers of the **shop** placed 4.14 orders on average when the truth predicts 3.82 (1.9 standard errors more), while those of the Social channel placed slightly fewer than expected (3.46 for 3.62, $-1.3$ standard errors). This is a sampling fluctuation (fairly rare, but not implausible) that spreads to the effects on orders **and** on spend, since spend is the product of the number of orders and the average order value. Moreover, the standard errors of the Tweedie model rest on a form of variance that is only approximate (2.6.3), which may make them a little optimistic (we have not checked this here). Remember the lesson: **an estimator can be more than two standard errors away from the truth without anything being wrong with the model**, because the sample is one realization among others; with twelve correlated comparisons, this is no cause for alarm.
