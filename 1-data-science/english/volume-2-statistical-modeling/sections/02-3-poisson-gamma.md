## 2.3 Poisson and Gamma regression

> 💡 **Intuition.** The owner would like to understand **how many** orders a customer places in the year, and **how much** they spend. In both cases, the mean is strictly positive and the effects are mostly **multiplicative**: a more active customer orders 20% more, whatever their starting level. This is exactly the job of the **log link**. For counts, we combine it with the **Poisson** distribution (or a more flexible variant); for positive amounts, with the **Gamma** distribution.

### 2.3.1 Counting: the Poisson model

For a count $Y_i\in\{0,1,2,\dots\}$ (see Volume I, section 2.2, for the Poisson distribution), the **Poisson regression** model states
$$Y_i\sim\text{Poisson}(\mu_i),\qquad \log\mu_i=\beta_0+\beta_1x_{i1}+\dots+\beta_px_{ip}.$$
This is the case $b(\theta)=e^\theta$ of the table in 2.1.3, with its canonical link, the log. An effect $\beta_j$ has a **multiplicative** interpretation: when $x_j$ increases by one unit, the mean number of orders is multiplied by $e^{\beta_j}$, called the **rate ratio** (RR).

Let us start with the simplest case: a single categorical variable, the acquisition channel.

```python hide
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

customers = pd.read_csv("data/customers.csv")
customers["channel"] = pd.Categorical(customers["acquisition_channel"], categories=["Shop", "Social", "Website"])

means = customers.groupby("channel", observed=True)["orders_per_year"].mean()
m_channel = smf.glm("orders_per_year ~ channel", customers, family=sm.families.Poisson()).fit()
print("observed means by channel:", means.round(4).to_dict())
print("ratios of means / Shop:", (means / means["Shop"]).round(4).to_dict())
print("exp(Poisson coefficients):", np.exp(m_channel.params).round(4).to_dict())
print("exp(Intercept) = mean of the shop:", round(float(np.exp(m_channel.params["Intercept"])), 4))
```
<!--output-->
```text
observed means by channel: {'Shop': 4.1369, 'Social': 3.4645, 'Website': 4.1971}
ratios of means / Shop: {'Shop': 1.0, 'Social': 0.8375, 'Website': 1.0145}
exp(Poisson coefficients): {'Intercept': 4.1369, 'channel[T.Social]': 0.8375, 'channel[T.Website]': 1.0145}
exp(Intercept) = mean of the shop: 4.1369
```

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

```python hide
rng = np.random.default_rng(23)
n = 1500
months_obs = rng.choice([3, 6, 9, 12], size=n)
p_newsletter = pd.Series(months_obs).map({3: 0.15, 6: 0.30, 9: 0.45, 12: 0.65}).to_numpy()
newsletter = rng.binomial(1, p_newsletter)
monthly_rate = 0.4 * 1.2 ** newsletter                     # orders per month: true RR = 1.2
sim = pd.DataFrame({"months": months_obs, "newsletter": newsletter, "orders": rng.poisson(monthly_rate * months_obs)})

naive = smf.glm("orders ~ newsletter", sim, family=sm.families.Poisson()).fit()
with_offset = smf.glm("orders ~ newsletter", sim, family=sm.families.Poisson(), offset=np.log(sim["months"])).fit()
free = smf.glm("orders ~ newsletter + np.log(months)", sim, family=sm.families.Poisson()).fit()

print("share of customers who subscribe to the newsletter:", round(float(sim["newsletter"].mean()), 3))
print("mean exposure: without newsletter =", round(sim.loc[sim.newsletter == 0, "months"].mean(), 2), "months | with newsletter =", round(sim.loc[sim.newsletter == 1, "months"].mean(), 2), "months")
g = sim.groupby("newsletter").agg(orders=("orders", "sum"), customer_months=("months", "sum"))
g["rate per customer-month"] = g["orders"] / g["customer_months"]
print(g.round(4).to_string())
print()
print("true RR of the newsletter         : 1.2")
print("RR ignoring the length of time    :", round(float(np.exp(naive.params["newsletter"])), 3))
print("RR with the offset log(months)    :", round(float(np.exp(with_offset.params["newsletter"])), 3),
      "  CI95 [", ", ".join(str(round(float(v), 3)) for v in np.exp(with_offset.conf_int().loc["newsletter"])), "]")
print("RR with log(months) left free     :", round(float(np.exp(free.params["newsletter"])), 3),
      "| coefficient of log(months):", round(float(free.params["np.log(months)"]), 3), "(expected: 1)")
```
<!--output-->
```text
share of customers who subscribe to the newsletter: 0.381
mean exposure: without newsletter = 6.44 months | with newsletter = 9.05 months
            orders  customer_months  rate per customer-month
newsletter                                                  
0             2360             5979                   0.3947
1             2451             5166                   0.4744

true RR of the newsletter         : 1.2
RR ignoring the length of time    : 1.69
RR with the offset log(months)    : 1.202   CI95 [ 1.136, 1.272 ]
RR with log(months) left free     : 1.196 | coefficient of log(months): 1.017 (expected: 1)
```

The newsletter subscribers (38% of the sample) are observed for **9.05 months** on average, against **6.44 months** for the others. The model without the offset therefore compares customers observed for very different lengths of time, and credits the newsletter with the effect of time: it announces an RR of **1.69** when the true one is 1.2. With the offset $\log(\text{months})$, we recover **1.202**, with a confidence interval (1.136 to 1.272) that contains the truth; it is also the ratio of the two rates of the table (in orders per customer-month), $0.4744/0.3947=1.202$. Finally, if we let the model estimate the coefficient of $\log(\text{months})$ freely, it finds **1.017**: very close to 1, which justifies imposing the offset. Here the length of observation is a **confounder**: it influences both the treatment (long-standing customers subscribe more often) and the outcome (they have had more time to order).

> 💡 **An offset means a rate.** The idea behind all this: the right quantity to compare is the number of orders **per customer-month**. With an offset, the Poisson model compares exactly rates. (For a model with a single binary variable, the RR with the offset is the ratio of the rates observed in the table above.)

### 2.3.3 When the variance exceeds the mean: overdispersion

The Poisson distribution requires $\mathrm{Var}(Y)=\mu$ ($\phi=1$). But in 2.1.1 we saw that the variance of the orders was 3.4 times the mean. A Poisson model can have good coefficients and very bad standard errors: we must **measure** this overdispersion.

**Two simple statistics.** If the model is correct, the Pearson statistic $X^2=\sum_i\dfrac{(y_i-\hat\mu_i)^2}{\hat\mu_i}$ and the deviance are roughly equal to their degrees of freedom ($n-p$); their ratios to the degrees of freedom should be close to 1. From this we get an estimate of the dispersion, $\hat\phi=X^2/(n-p)$.

```python hide
y = customers["orders_per_year"].to_numpy()
mu = poisson.fittedvalues.to_numpy()
print("Pearson X² =", round(poisson.pearson_chi2, 1), "| degrees of freedom =", int(poisson.df_resid), "| estimated phi =", round(poisson.pearson_chi2 / poisson.df_resid, 3))
print("deviance   =", round(poisson.deviance, 1), "| deviance / df =", round(poisson.deviance / poisson.df_resid, 3))

# Cameron and Trivedi test (1990): under Poisson, E[(y-mu)² - y] = 0; under "variance = mu + alpha mu²", E[(y-mu)² - y] = alpha mu²
aux = ((y - mu) ** 2 - y) / mu
reg = sm.OLS(aux, mu).fit()        # regression of ((y-mu)²-y)/mu on mu, without intercept: the slope estimates alpha
print("alpha estimated by Cameron-Trivedi:", round(float(reg.params[0]), 3), "| t =", round(float(reg.tvalues[0]), 2))
```
<!--output-->
```text
Pearson X² = 6774.2 | degrees of freedom = 1995 | estimated phi = 3.396
deviance   = 6293.0 | deviance / df = 3.154
alpha estimated by Cameron-Trivedi: 0.609 | t = 12.47
```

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

```python hide
rng = np.random.default_rng(3)
mu0, alpha0, N = 4.0, 0.6, 400_000
lam = rng.gamma(shape=1 / alpha0, scale=mu0 * alpha0, size=N)       # Gamma with mean mu0 and variance alpha0 * mu0²
draws = rng.poisson(lam)
print(f"simulation: mean = {draws.mean():.3f} | variance = {draws.var():.3f}")
print(f"formula   : mean = {mu0:.3f} | variance = {mu0 + alpha0 * mu0**2:.3f}")

formula = "orders_per_year ~ age + channel + welcome_offer"
quasi = smf.glm(formula, customers, family=sm.families.Poisson()).fit(scale="X2")
robust = smf.glm(formula, customers, family=sm.families.Poisson()).fit(cov_type="HC0")
nb = smf.negativebinomial(formula, customers).fit(disp=0)

comp = pd.DataFrame({
    "coef Poisson": poisson.params, "coef NB": nb.params[poisson.params.index],
    "se Poisson": poisson.bse, "se quasi-Poisson": quasi.bse, "se robust": robust.bse, "se NB": nb.bse[poisson.params.index],
})
print()
print(comp.round(4).to_string())
print()
print("ratio se quasi-Poisson / se Poisson:", round(float((quasi.bse / poisson.bse).mean()), 3), "| square root of phi =", round(float(np.sqrt(poisson.pearson_chi2 / poisson.df_resid)), 3))
print("alpha (negative binomial) =", round(float(nb.params["alpha"]), 3), "| CI95:", [round(float(v), 3) for v in nb.conf_int().loc["alpha"]])
lr = 2 * (nb.llf - poisson.llf)
log10_p = stats.norm.logsf(np.sqrt(lr)) / np.log(10)      # 0.5 × P(chi-squared with 1 df > lr) = P(N(0,1) > sqrt(lr)); on the log scale to avoid underflow
print(f"AIC Poisson = {poisson.aic:.1f} | AIC negative binomial = {nb.aic:.1f} | LR: 2(l_NB - l_Poisson) = {lr:.1f}, log10(p) = {log10_p:.0f}")
```
<!--output-->
```text
simulation: mean = 4.004 | variance = 13.640
formula   : mean = 4.000 | variance = 13.600

                    coef Poisson  coef NB  se Poisson  se quasi-Poisson  se robust   se NB
Intercept                 1.4637   1.4681      0.0458            0.0844     0.0837  0.0840
channel[T.Social]        -0.1762  -0.1765      0.0289            0.0532     0.0529  0.0520
channel[T.Website]        0.0151   0.0148      0.0288            0.0531     0.0529  0.0534
age                      -0.0010  -0.0011      0.0011            0.0020     0.0019  0.0020
welcome_offer            -0.0189  -0.0156      0.0227            0.0419     0.0419  0.0411

ratio se quasi-Poisson / se Poisson: 1.843 | square root of phi = 1.843
alpha (negative binomial) = 0.584 | CI95: [0.528, 0.639]
AIC Poisson = 11715.5 | AIC negative binomial = 9768.7 | LR: 2(l_NB - l_Poisson) = 1948.8, log10(p) = -425
```

Three observations. (1) The simulation confirms the proposition: simulated variance 13.64 against 13.60 from the formula $\mu+\alpha\mu^2$ with $\mu=4$ and $\alpha=0.6$. (2) The **coefficients** of Poisson and of the negative binomial are almost identical (for example $-0.176$ for the Social channel in both cases): overdispersion does not bias the estimated mean, provided the mean itself is well modeled. (3) The **standard errors** of Poisson are too small: 0.0289 for the Social channel, against 0.0532 (quasi-Poisson), 0.0529 (robust) and 0.0520 (negative binomial). The three corrections agree, and the quasi-Poisson/Poisson ratio is exactly $\sqrt{\hat\phi}=1.843$, as announced. Here the conclusions do not change (the effect of the Social channel remains significant: $z=-0.176/0.053\approx-3.3$), but in a borderline case, the too-small standard error of Poisson would have turned a doubtful effect into a "significant" one.

The negative binomial estimates $\hat\alpha=0.584$ (interval from 0.528 to 0.639), consistent with the Cameron-Trivedi estimate, and brings the AIC down from 11,715.5 to 9,768.7: a gain of nearly 1,950 points. The likelihood ratio is 1,948.8, a p-value of about $10^{-425}$: the overdispersion is beyond dispute.

> 📐 **A subtlety of the likelihood ratio test.** Testing $\alpha=0$ means testing a parameter **on the boundary** of its domain ($\alpha\ge0$). In that case, the distribution of $2(\ell_{NB}-\ell_{Poisson})$ under $H_0$ is not a chi-squared with 1 df, but an equal **mixture** of a mass at 0 and a chi-squared with 1 df: the correct p-value is half that of the chi-squared, hence the factor $0.5$ in the code. Here the gap is so large that the conclusion does not change.

To judge whether the negative binomial describes **the whole distribution** of the counts better, let us compare the observed frequencies with the frequencies each model predicts (the average, over all customers, of the predicted probabilities of each value).

```python hide
values = np.arange(0, 16)
obs = np.array([(y == k).mean() for k in values])
mu_p = poisson.fittedvalues.to_numpy()
mu_nb = np.asarray(nb.predict())
a = float(nb.params["alpha"])
pred_p = np.array([stats.poisson.pmf(k, mu_p).mean() for k in values])
pred_nb = np.array([stats.nbinom.pmf(k, 1 / a, (1 / a) / ((1 / a) + mu_nb)).mean() for k in values])
print(pd.DataFrame({"observed": obs, "Poisson": pred_p, "negative binomial": pred_nb}, index=values).round(3).head(8).to_string())
print()
print("mean absolute gap to the observed frequencies: Poisson =", round(float(np.abs(obs - pred_p).mean()), 4), "| negative binomial =", round(float(np.abs(obs - pred_nb).mean()), 4))

fig, ax = plt.subplots(figsize=(7.2, 4.2))
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
ax.bar(values, obs, color="#c3c2b7", width=0.8, label="observed")
ax.plot(values, pred_p, "o-", color=ORANGE, lw=1.8, ms=4, label="fitted Poisson")
ax.plot(values, pred_nb, "s-", color=BLUE, lw=1.8, ms=4, label="fitted negative binomial")
ax.set_xlabel("number of orders in the year"); ax.set_ylabel("proportion of customers")
ax.set_title("Which distribution describes the counts best?"); ax.legend(frameon=False)
plt.tight_layout()
plt.savefig("figures/ch02-poisson-vs-nb.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
   observed  Poisson  negative binomial
0     0.130    0.022              0.133
1     0.154    0.082              0.157
2     0.158    0.156              0.147
3     0.130    0.199              0.126
4     0.096    0.192              0.103
5     0.088    0.149              0.081
6     0.060    0.097              0.063
7     0.048    0.055              0.048

mean absolute gap to the observed frequencies: Poisson = 0.033 | negative binomial = 0.0035
figure saved
```

![Distribution of the number of orders per customer (bars) and distributions predicted by the Poisson model (orange) and by the negative binomial model (blue).](figures/ch02-poisson-vs-nb.png)

The fitted Poisson distribution (orange curve) has the wrong shape: it predicts a peak at 3 orders (about 20% of customers) that does not exist in the data, only 2.2% of customers with zero orders (13.0% observed) and not enough very active customers. The negative binomial (blue) follows the bars almost perfectly: 13.3% at zero, 15.7% at one order, a correct tail. The mean absolute gap to the observed frequencies is about **ten times smaller** (0.0035 against 0.033). Notice that the negative binomial reproduces the apparent **excess of zeros** all by itself: we will see in section 2.6 whether a "zero-inflated" model adds anything more.

### 2.3.4 Modeling amounts: the Gamma distribution

Spending is **positive**, **skewed**, and its spread grows with its level: a customer who spends \$1,000 varies by many more dollars than a customer who spends \$50. A remarkable property of the **Gamma** distribution is that its **coefficient of variation** $\sqrt{\mathrm{Var}}/\mu$ is **constant**: with $\mathrm{Var}(Y)=\phi\mu^2$, it equals $\sqrt\phi$, whatever $\mu$ is. This is exactly what we often observe with amounts (an uncertainty *proportional* to the level). The **Gamma regression model with a log link** states
$$Y_i\sim\text{Gamma}(\text{mean }\mu_i,\ \mathrm{Var}=\phi\mu_i^2),\qquad \log\mu_i=x_i^\top\beta.$$
A coefficient $\beta_j$ again multiplies the mean by $e^{\beta_j}$. We cannot include the customers at zero (the Gamma distribution is strictly positive), so we restrict ourselves to the **buyers**, and the effects must be read "*among customers who bought*". Section 2.6 will show how to deal with the zeros.

```python hide
buyers = customers[customers["annual_spend"] > 0].copy()
print("buyers:", len(buyers), "out of", len(customers), "| mean spend = $" + str(round(buyers["annual_spend"].mean(), 1)), "| median = $" + str(round(buyers["annual_spend"].median(), 1)))

formula_s = "annual_spend ~ age + channel + welcome_offer"
gamma = smf.glm(formula_s, buyers, family=sm.families.Gamma(sm.families.links.Log())).fit(scale="X2")
print()
print(gamma.summary().tables[1])
phi = gamma.scale
print()
print("estimated dispersion phi =", round(phi, 3), "| implied coefficient of variation =", round(float(np.sqrt(phi)), 3))
```
<!--output-->
```text
buyers: 1740 out of 2000 | mean spend = $283.9 | median = $193.4

======================================================================================
                         coef    std err          z      P>|z|      [0.025      0.975]
--------------------------------------------------------------------------------------
Intercept              5.6086      0.098     57.234      0.000       5.417       5.801
channel[T.Social]     -0.4988      0.061     -8.181      0.000      -0.618      -0.379
channel[T.Website]    -0.1518      0.063     -2.425      0.015      -0.275      -0.029
age                    0.0075      0.002      3.295      0.001       0.003       0.012
welcome_offer         -0.0098      0.048     -0.203      0.839      -0.104       0.085
======================================================================================

estimated dispersion phi = 1.009 | implied coefficient of variation = 1.004
```

Among the 1,740 buyers (87% of customers), the mean spend is \$283.9 and the median \$193.4. The effects read as percentages of the mean spend, **among buyers**:

- **Social**: $e^{-0.499}=0.61$: buyers acquired through social media spend about **39% less** than those of the shop ($p<0.001$).
- **Website**: $e^{-0.152}=0.86$: about 14% less than the shop ($p=0.015$).
- **Age**: $+0.0075$ per year, that is, $+0.75\%$ per year and $e^{0.075}\approx1.078$, or $+7.8\%$, for ten years ($p=0.001$): older customers spend a little more.
- **Offer**: no detectable effect ($p=0.84$).

The estimated dispersion is $\hat\phi=1.009$, so a **coefficient of variation of about 1**: the standard deviation of spend is roughly equal to its mean (as for an exponential distribution, the special case of the Gamma with shape 1). This is a large dispersion, explained here by the fact that an annual spend combines a number of orders (very variable) and an average order value (variable too).

**Estimation by hand.** Our IRLS program (2.1.5; workbook, application 2.5) also handles the Gamma distribution with a log link. For the Gamma distribution, the dispersion $\phi$ is unknown; we estimate it by $\hat\phi=X^2/(n-p)$ and multiply the covariance matrix by $\hat\phi$.

```python hide
from patsy import dmatrices

Ys, Xs_ = dmatrices(formula_s, buyers, return_type="dataframe")
r = irls(Xs_.to_numpy(), Ys.to_numpy().ravel(), "gamma_log")
mu_s = r["mu"]
phi_hand = np.sum((Ys.to_numpy().ravel() - mu_s) ** 2 / mu_s**2) / (len(buyers) - Xs_.shape[1])
se_hand = np.sqrt(np.diag(r["cov"]) * phi_hand)
print(pd.DataFrame({"coef by hand": r["beta"], "coef statsmodels": gamma.params.to_numpy(), "se by hand": se_hand, "se statsmodels": gamma.bse.to_numpy()},
                   index=Xs_.columns).round(5).to_string())
print("phi (by hand) =", round(float(phi_hand), 4), "| phi (statsmodels) =", round(phi, 4), "| iterations:", r["iterations"])
```
<!--output-->
```text
                    coef by hand  coef statsmodels  se by hand  se statsmodels
Intercept                5.60858           5.60858     0.09799         0.09799
channel[T.Social]       -0.49879          -0.49879     0.06097         0.06097
channel[T.Website]      -0.15181          -0.15181     0.06260         0.06260
age                      0.00754           0.00754     0.00229         0.00229
welcome_offer           -0.00980          -0.00980     0.04819         0.04819
phi (by hand) = 1.0088 | phi (statsmodels) = 1.0088 | iterations: 11
```

Our IRLS and `statsmodels` give the same coefficients, the same standard errors (to five decimals) and the same dispersion ($\hat\phi=1.0088$). Notice the number of iterations: **11**, against 5 for logistic regression. The log link is not the canonical link of the Gamma distribution, so Fisher scoring is no longer identical to Newton's method and convergence is a little slower.

**Why not simply take the logarithm?** Another, very common approach is to regress $\log Y$ on $x$ by least squares, then read $e^{\beta_j}$. The two methods do **not** answer the same question:

- The regression of $\log Y$ models **$E[\log Y\mid x]$**. Going back to dollars with $e^{\hat\beta^\top x}$ gives an estimate of the **median** (or of the geometric mean), **not of the mean**: by Jensen's inequality, $E[\log Y]\le\log E[Y]$, so we systematically underestimate the mean. For a lognormal distribution with parameter $\sigma^2$, the missing factor is $e^{\sigma^2/2}$.
- Gamma regression models **$\log E[Y\mid x]$**: the mean, directly, with no correction.

The two almost coincide for ratios of means if the dispersion is constant, but not for **predictions in dollars** (and therefore not for total revenue).

```python hide
ols_log = smf.ols("np.log(annual_spend) ~ age + channel + welcome_offer", buyers).fit()
print(pd.DataFrame({"effect (Gamma, log)": gamma.params, "effect (OLS on log y)": ols_log.params}).round(4).to_string())
print()
y_s = buyers["annual_spend"]
naive_log = np.exp(ols_log.fittedvalues)
smearing = naive_log * np.mean(np.exp(ols_log.resid))                  # Duan's correction ("smearing")
print("observed mean spend                                        : $" + str(round(float(y_s.mean()), 1)))
print("mean of the Gamma predictions (log link)                   : $" + str(round(float(gamma.fittedvalues.mean()), 1)))
print("mean of the predictions exp(OLS on log y), uncorrected     : $" + str(round(float(naive_log.mean()), 1)))
print("same with Duan's correction                                : $" + str(round(float(smearing.mean()), 1)))
print()
by_channel = pd.DataFrame({"observed": y_s.groupby(buyers["channel"], observed=True).mean(),
                           "Gamma": gamma.fittedvalues.groupby(buyers["channel"], observed=True).mean(),
                           "exp(OLS log)": naive_log.groupby(buyers["channel"], observed=True).mean()})
print(by_channel.round(1).to_string())
```
<!--output-->
```text
                    effect (Gamma, log)  effect (OLS on log y)
Intercept                        5.6086                 5.1977
channel[T.Social]               -0.4988                -0.4608
channel[T.Website]              -0.1518                -0.1381
age                              0.0075                 0.0075
welcome_offer                   -0.0098                -0.0238

observed mean spend                                        : $283.9
mean of the Gamma predictions (log link)                   : $284.0
mean of the predictions exp(OLS on log y), uncorrected     : $189.9
same with Duan's correction                                : $283.1

         observed  Gamma  exp(OLS log)
channel                               
Shop        355.0  356.6         234.6
Social      216.8  217.0         148.2
Website     307.2  306.1         204.1
```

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
