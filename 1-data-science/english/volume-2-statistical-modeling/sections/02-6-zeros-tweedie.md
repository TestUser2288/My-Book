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

```python hide
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from scipy.special import expit

rng = np.random.default_rng(26)
pi, mu = 0.2, 3.0
active = rng.random(400_000) >= pi
y = np.where(active, rng.poisson(mu, 400_000), 0)
print(f"simulated ZIP  : P(0) = {np.mean(y == 0):.4f} | mean = {y.mean():.3f} | variance = {y.var():.3f} | variance / mean = {y.var() / y.mean():.3f}")
print(f"theoretical ZIP: P(0) = {pi + (1 - pi) * np.exp(-mu):.4f} | mean = {(1 - pi) * mu:.3f} | variance = {(1 - pi) * mu * (1 + pi * mu):.3f} | variance / mean = {1 + pi * mu:.3f}")
print(f"Poisson(3)     : P(0) = {np.exp(-mu):.4f}")
```
<!--output-->
```text
simulated ZIP  : P(0) = 0.2407 | mean = 2.398 | variance = 3.836 | variance / mean = 1.600
theoretical ZIP: P(0) = 0.2398 | mean = 2.400 | variance = 3.840 | variance / mean = 1.600
Poisson(3)     : P(0) = 0.0498
```

The simulation confirms the formulas: 24.07% of zeros (theory: 23.98%), mean 2.398 (2.400), variance 3.836 (3.840). The variance/mean ratio is 1.600, which is indeed $1+\pi\mu=1+0.2\times3$: a dataset containing *no* heterogeneity of rates at all, only dormant customers, would already look overdispersed. For comparison, a Poisson(3) distribution would have only 4.98% of zeros.

### 2.6.2 Do our counts have "too many" zeros?

In 2.3.3 we found that the negative binomial already reproduces the 13% of zeros. Does a zero-inflated model add anything more? Let us compare four models on `orders_per_year`: Poisson, ZIP, negative binomial, ZINB (zero-inflated negative binomial). For the "inflation" part, we take a constant probability $\pi$.

```python hide-code
customers = pd.read_csv("data/customers.csv")
customers["channel"] = pd.Categorical(customers["acquisition_channel"], categories=["Shop", "Social", "Website"])
X = sm.add_constant(pd.get_dummies(customers[["age", "channel"]], drop_first=True, dtype=float))
y_c = customers["orders_per_year"]
infl = np.ones((len(customers), 1))

poi = sm.Poisson(y_c, X).fit(disp=0)
zip_ = sm.ZeroInflatedPoisson(y_c, X, exog_infl=infl).fit(disp=0, maxiter=300)
nb = sm.NegativeBinomial(y_c, X).fit(disp=0)
zinb = sm.ZeroInflatedNegativeBinomialP(y_c, X, exog_infl=infl, p=2).fit(disp=0, maxiter=500)

rows = []
for name, r in [("Poisson", poi), ("ZIP", zip_), ("negative binomial", nb), ("ZINB", zinb)]:
    pi_hat = float(expit(r.params["inflate_const"])) if "inflate_const" in r.params.index else 0.0
    rows.append({"model": name, "parameters": len(r.params), "log-likelihood": r.llf, "AIC": r.aic, "estimated pi": pi_hat})
print(pd.DataFrame(rows).round(4).to_string(index=False))
print()
print("observed share of zeros:", round(float((y_c == 0).mean()), 4))
print("alpha (NB) =", round(float(nb.params["alpha"]), 3), "| alpha (ZINB) =", round(float(zinb.params["alpha"]), 3))
```
<!--output-->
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

```python hide
rng = np.random.default_rng(27)
n = 1500
x = rng.normal(size=n)
dormant = rng.random(n) < 0.25
y_sim = np.where(dormant, 0, rng.poisson(np.exp(0.9 + 0.4 * x)))
Xs = sm.add_constant(pd.DataFrame({"x": x}))
inf1 = np.ones((n, 1))

poi_s = sm.Poisson(y_sim, Xs).fit(disp=0)
nb_s = sm.NegativeBinomial(y_sim, Xs).fit(disp=0)
zip_s = sm.ZeroInflatedPoisson(y_sim, Xs, exog_infl=inf1).fit(disp=0, maxiter=300)

print("observed share of zeros:", round(float((y_sim == 0).mean()), 3), "| simulated share of dormant accounts:", round(float(dormant.mean()), 3))
for name, r in [("Poisson", poi_s), ("negative binomial", nb_s), ("ZIP", zip_s)]:
    print(f"{name:18s}: AIC = {r.aic:8.1f}")
print()
print("ZIP: estimated pi =", round(float(expit(zip_s.params["inflate_const"])), 3), "| proportion of dormant accounts actually simulated:", round(float(dormant.mean()), 3), "(programmed probability: 0.25)")
print("ZIP: count coefficients (const, x) =", zip_s.params[["const", "x"]].round(3).to_numpy(), "(true: 0.9, 0.4)")
print("negative binomial: coefficients (const, x) =", nb_s.params[["const", "x"]].round(3).to_numpy(), "| alpha =", round(float(nb_s.params["alpha"]), 3))
```
<!--output-->
```text
observed share of zeros: 0.316 | simulated share of dormant accounts: 0.23
Poisson           : AIC =   5786.0
negative binomial : AIC =   5505.3
ZIP               : AIC =   5292.1

ZIP: estimated pi = 0.233 | proportion of dormant accounts actually simulated: 0.23 (programmed probability: 0.25)
ZIP: count coefficients (const, x) = [0.871 0.418] (true: 0.9, 0.4)
negative binomial: coefficients (const, x) = [0.606 0.407] | alpha = 0.448
```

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

```python hide
rng = np.random.default_rng(28)
p_tw, phi_tw, N = 1.5, 20.0, 400_000
rows = []
for mu_tw in (50.0, 200.0):
    lam = mu_tw ** (2 - p_tw) / (phi_tw * (2 - p_tw))
    alpha = (2 - p_tw) / (p_tw - 1)
    theta = phi_tw * (p_tw - 1) * mu_tw ** (p_tw - 1)
    n_orders = rng.poisson(lam, N)
    y_tw = np.where(n_orders > 0, rng.gamma(np.maximum(n_orders, 1) * alpha, theta), 0.0)
    rows.append({"mean mu": mu_tw, "lambda": lam, "shape alpha": alpha, "scale theta": theta,
                 "simulated P(0)": np.mean(y_tw == 0), "P(0) = exp(-lambda)": np.exp(-lam),
                 "simulated mean": y_tw.mean(), "simulated variance": y_tw.var(), "phi * mu^p": phi_tw * mu_tw ** p_tw})
print(pd.DataFrame(rows).round(3).T.to_string(header=False))
```
<!--output-->
```text
mean mu                50.000    200.000
lambda                  0.707      1.414
shape alpha             1.000      1.000
scale theta            70.711    141.421
simulated P(0)          0.492      0.243
P(0) = exp(-lambda)     0.493      0.243
simulated mean         49.984    200.039
simulated variance   7048.066  56394.773
phi * mu^p           7071.068  56568.542
```

For $\mu=50$: $\lambda=0.707$ orders on average, $\alpha=1$ (the amounts are exponential), $\theta=70.7$; the simulated proportion of zeros is 49.2% for 49.3% expected ($e^{-\lambda}$), the mean 49.98 and the variance 7,048 for $\phi\mu^p=7{,}071$. For $\mu=200$: 24.3% of zeros for 24.3% expected, mean 200.04, variance 56,395 for 56,569. The formulas are therefore verified. Notice the last property in passing: when the mean goes from 50 to 200, the proportion of zeros **falls from 49% to 24%**: big customers are less often at zero.

**Estimating the power $p$.** The parameter $p$ is not known: we choose it by maximum likelihood (compute the log-likelihood for several values of $p$ and keep the best). The Tweedie density is an infinite series, but the R package `mgcv` computes it accurately and estimates $p$: we use it here. (The `Tweedie` family of `statsmodels` fits the coefficients very well for a fixed $p$; but its log-likelihood is approximate, which makes it unreliable for comparing values of $p$.)

```r hide
suppressPackageStartupMessages(library(mgcv))
customers <- read.csv("data/customers.csv")
customers$channel <- factor(customers$acquisition_channel, levels = c("Shop", "Social", "Website"))
f <- annual_spend ~ age + channel + welcome_offer

powers <- c(1.2, 1.3, 1.4, 1.45, 1.5, 1.6, 1.7, 1.8)
loglik <- sapply(powers, function(p) as.numeric(logLik(gam(f, family = Tweedie(p = p, link = "log"), data = customers, method = "REML"))))
print(data.frame(p = powers, log_likelihood = round(loglik, 1)))

m <- gam(f, family = tw(), data = customers, method = "REML")          # tw() estimates p along with the coefficients
p_hat <- m$family$getTheta(TRUE)
cat("estimated power p:", round(p_hat, 3), "| dispersion phi:", round(m$scale, 2), "\n")
print(round(summary(m)$p.table, 4))

mu <- fitted(m)
zeros_pred <- mean(exp(-mu^(2 - p_hat) / (m$scale * (2 - p_hat))))
cat("share of zeros predicted by the Tweedie model:", round(zeros_pred, 3), "| observed:", round(mean(customers$annual_spend == 0), 3), "\n")
```
<!--output-->
```text
     p log_likelihood
1 1.20       -12492.1
2 1.30       -12352.9
3 1.40       -12304.5
4 1.45       -12299.8
5 1.50       -12306.0
6 1.60       -12352.6
7 1.70       -12460.1
8 1.80       -12680.0
estimated power p: 1.447 | dispersion phi: 19.78 
               Estimate Std. Error  t value Pr(>|t|)
(Intercept)      5.4730     0.0877  62.4383   0.0000
age              0.0081     0.0021   3.9372   0.0001
channelSocial   -0.5553     0.0547 -10.1570   0.0000
channelWebsite  -0.1509     0.0542  -2.7858   0.0054
welcome_offer   -0.0142     0.0435  -0.3260   0.7444
share of zeros predicted by the Tweedie model: 0.153 | observed: 0.13 
```

The log-likelihood is highest at $p=1.45$ ($-12{,}299.8$); it drops by 4.7 units at $p=1.4$ and by 6.2 at $p=1.5$, then much more further away (by 192 units at $p=1.2$ and 380 at $p=1.8$): the power is well determined. `tw()` estimates it at $\hat p=1.447$, with $\hat\phi=19.78$: the variance of spend is about $19.8\,\mu^{1.447}$, between that of Poisson ($p=1$) and that of Gamma ($p=2$). The coefficients read as multiplicative effects on the **mean spend of all customers** (zeros included): Social, $e^{-0.555}=0.57$ (43% less spend than the shop, against $-39\%$ among buyers only in 2.3.4: the effect is stronger because it also includes a lower probability of buying); Website, $e^{-0.151}=0.86$; age, $+0.8\%$ per year; offer, no detectable effect ($p=0.74$).

The check on the last line is instructive: the Tweedie model predicts **15.3% of zeros**, whereas we observe **13.0%**. The gap is modest, but it comes from the approximate nature of the model (pitfall 4 below): the true number of orders is overdispersed, not simply Poisson.

### 2.6.4 An alternative: the two-part model

Instead of a single distribution, we can break down $E[Y\mid x]=P(Y>0\mid x)\times E[Y\mid Y>0,x]$ and model each factor separately: a **logistic** regression for whether the customer buys, then a **Gamma** regression (log link) for the amount spent by the buyers. This is the hurdle model applied to a continuous variable. Let us compare it with Tweedie on what matters: the predicted mean spend, by channel and by tenth of predicted spend.

```python hide
f_rhs = "age + channel + welcome_offer"
customers["buys"] = (customers["annual_spend"] > 0).astype(int)
part1 = smf.glm("buys ~ " + f_rhs, customers, family=sm.families.Binomial()).fit()
buyers = customers[customers["buys"] == 1]
part2 = smf.glm("annual_spend ~ " + f_rhs, buyers, family=sm.families.Gamma(sm.families.links.Log())).fit(scale="X2")
mu_two = part1.predict(customers) * part2.predict(customers)                  # E[Y|x] = P(buys|x) × E[amount|buys, x]

tw = smf.glm("annual_spend ~ " + f_rhs, customers, family=sm.families.Tweedie(var_power=1.45, link=sm.families.links.Log())).fit(scale="X2")
mu_tw = tw.fittedvalues

print("Tweedie coefficients (p = 1.45):", tw.params.round(4).to_dict())
print()
tab = pd.DataFrame({"observed": customers.groupby("channel", observed=True)["annual_spend"].mean(),
                    "Tweedie": mu_tw.groupby(customers["channel"], observed=True).mean(),
                    "two-part": mu_two.groupby(customers["channel"], observed=True).mean()})
tab.loc["all customers"] = [customers["annual_spend"].mean(), mu_tw.mean(), mu_two.mean()]
print(tab.round(1).to_string())

# calibration by tenth of predicted spend
classes = pd.qcut(mu_two, 10, labels=False)
dec = pd.DataFrame({"observed": customers["annual_spend"], "Tweedie": mu_tw, "two-part": mu_two, "tenth": classes}).groupby("tenth").mean()
print()
print(dec.round(1).to_string())
print()
print("mean absolute gap, by tenth: Tweedie =", round(float((dec["Tweedie"] - dec["observed"]).abs().mean()), 2),
      "| two-part =", round(float((dec["two-part"] - dec["observed"]).abs().mean()), 2))
print("share of zeros predicted by the two-part model:", round(float(1 - part1.fittedvalues.mean()), 3))
```
<!--output-->
```text
Tweedie coefficients (p = 1.45): {'Intercept': 5.4729, 'channel[T.Social]': -0.5553, 'channel[T.Website]': -0.151, 'age': 0.0081, 'welcome_offer': -0.0142}

               observed  Tweedie  two-part
channel                                   
Shop              316.3    316.7     317.2
Social            182.5    182.8     183.0
Website           272.9    272.3     271.7
all customers     247.0    247.0     247.0

       observed  Tweedie  two-part
tenth                             
0         170.6    163.0     162.4
1         173.0    175.8     175.7
2         199.4    186.9     187.4
3         192.2    202.6     203.7
4         205.4    244.2     243.5
5         268.8    266.7     266.1
6         316.1    280.3     280.0
7         280.8    294.8     294.7
8         338.7    313.1     313.3
9         331.8    345.3     345.9

mean absolute gap, by tenth: Tweedie = 16.3 | two-part = 16.49
share of zeros predicted by the two-part model: 0.13
```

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
