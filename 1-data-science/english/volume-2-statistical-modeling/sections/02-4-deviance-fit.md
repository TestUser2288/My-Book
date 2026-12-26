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

```python hide-code
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from scipy.special import xlogy

def unit_deviance(family, y, mu):
    """Unit deviance d(y, mu) for each observation (xlogy handles the convention 0 log 0 = 0)."""
    if family == "normal":
        return (y - mu) ** 2
    if family == "poisson":
        return 2 * (xlogy(y, y / mu) - (y - mu))
    if family == "bernoulli":
        return 2 * (xlogy(y, y / mu) + xlogy(1 - y, (1 - y) / (1 - mu)))
    if family == "gamma":
        return 2 * (-np.log(y / mu) + (y - mu) / mu)

y4 = np.array([2.0, 5, 3, 8])
mu4 = np.full(4, y4.mean())
print("deviance by hand     :", round(float(unit_deviance("poisson", y4, mu4).sum()), 4))
print("Pearson X² by hand   :", round(float((((y4 - mu4) ** 2) / mu4).sum()), 4))
m4 = sm.GLM(y4, np.ones((4, 1)), family=sm.families.Poisson()).fit()
print("deviance statsmodels :", round(float(m4.deviance), 4), "| Pearson statsmodels:", round(float(m4.pearson_chi2), 4))

# The three models of sections 2.2 and 2.3, on the real data
customers = pd.read_csv("data/customers.csv")
customers["channel"] = pd.Categorical(customers["acquisition_channel"], categories=["Shop", "Social", "Website"])
logi = smf.glm("repurchase_12m ~ welcome_offer + age + channel", customers, family=sm.families.Binomial()).fit()
poi = smf.glm("orders_per_year ~ age + channel + welcome_offer", customers, family=sm.families.Poisson()).fit()
buyers = customers[customers["annual_spend"] > 0]
gam = smf.glm("annual_spend ~ age + channel + welcome_offer", buyers, family=sm.families.Gamma(sm.families.links.Log())).fit(scale="X2")

rows = []
for name, fam, res, y in [("logistic", "bernoulli", logi, customers["repurchase_12m"]), ("Poisson", "poisson", poi, customers["orders_per_year"]),
                          ("Gamma", "gamma", gam, buyers["annual_spend"])]:
    d_hand = unit_deviance(fam, y.to_numpy(float), res.fittedvalues.to_numpy()).sum()
    mu_null = np.full(len(y), y.mean())
    d_null = unit_deviance(fam, y.to_numpy(float), mu_null).sum()
    rows.append({"model": name, "deviance (by hand)": d_hand, "deviance (statsmodels)": res.deviance, "null deviance (by hand)": d_null,
                 "null deviance (statsmodels)": res.null_deviance, "share of deviance explained": 1 - d_hand / d_null})
print()
print(pd.DataFrame(rows).round(3).to_string(index=False))
```
<!--output-->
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


```python hide-code
def lr_test(full, reduced, df):
    delta = reduced.deviance - full.deviance
    return delta, df, stats.chi2.sf(delta, df)

formula_f = "repurchase_12m ~ welcome_offer + age + channel"
full = smf.glm(formula_f, customers, family=sm.families.Binomial()).fit()
trials = [("channel (2 df)", "repurchase_12m ~ welcome_offer + age", 2),
          ("age (1 df)", "repurchase_12m ~ welcome_offer + channel", 1),
          ("welcome_offer (1 df)", "repurchase_12m ~ age + channel", 1)]
wald = full.wald_test_terms(scalar=True).table
rows = []
for name, f_reduced, df in trials:
    reduced = smf.glm(f_reduced, customers, family=sm.families.Binomial()).fit()
    delta, q, p_lr = lr_test(full, reduced, df)
    term = name.split(" ")[0]
    rows.append({"variable removed": name, "D reduced - D full": delta, "p (likelihood ratio)": p_lr,
                 "p (Wald)": wald.loc[term, "pvalue"]})
print(pd.DataFrame(rows).round(4).to_string(index=False))
print()
print("deviance of the full model:", round(full.deviance, 2), "| deviance without the offer:", round(smf.glm("repurchase_12m ~ age + channel", customers, family=sm.families.Binomial()).fit().deviance, 2))
```
<!--output-->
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

```python hide
f_gamma = "annual_spend ~ age + channel + welcome_offer"
g_full = smf.glm(f_gamma, buyers, family=sm.families.Gamma(sm.families.links.Log())).fit(scale="X2")
phi_g = g_full.scale
for name, f_reduced, df in [("channel (2 df)", "annual_spend ~ age + welcome_offer", 2), ("welcome_offer (1 df)", "annual_spend ~ age + channel", 1)]:
    g_reduced = smf.glm(f_reduced, buyers, family=sm.families.Gamma(sm.families.links.Log())).fit(scale="X2")
    F = (g_reduced.deviance - g_full.deviance) / df / phi_g
    print(f"{name:21s}: F = {F:7.2f} on ({df}, {int(g_full.df_resid)}) df | p = {stats.f.sf(F, df, g_full.df_resid):.2e}")
```
<!--output-->
```text
channel (2 df)       : F =   37.09 on (2, 1735) df | p = 1.69e-16
welcome_offer (1 df) : F =    0.04 on (1, 1735) df | p = 8.39e-01
```

The channel has a very clear effect on the spend of the buyers ($F=37.09$ on $(2,\,1{,}735)$ degrees of freedom, $p\approx10^{-16}$); the offer has none ($F=0.04$, $p=0.84$). For a single degree of freedom, $F$ is very close to the square of the Wald statistic (they are exactly equal only in linear regression) and the two tests give almost the same p-value: here we find again the p-value 0.839 of the table in section 2.3.4.

### 2.4.3 The residuals of a GLM

In linear regression, the residual is $y_i-\hat y_i$, and its plot against the fitted value should look like a cloud with no structure. In a GLM, the variance changes with the mean, so the raw residuals $y_i-\hat\mu_i$ are not comparable with one another. We **standardize** them:

- **Pearson residual**: $r_i^P=\dfrac{y_i-\hat\mu_i}{\sqrt{V(\hat\mu_i)}}$ (we divide by the expected standard deviation, up to the factor $\sqrt\phi$). The sum of their squares is the Pearson statistic $X^2$.
- **Deviance residual**: $r_i^D=\mathrm{sign}(y_i-\hat\mu_i)\sqrt{d(y_i,\hat\mu_i)}$. The sum of their squares is the deviance $D$. Their distribution is often closer to normal than that of the Pearson residuals.

```python hide
r_p = poi.resid_pearson.to_numpy()
r_d = poi.resid_deviance.to_numpy()
print("Poisson: sum of squares of the Pearson residuals  =", round(float((r_p ** 2).sum()), 1), "| X² =", round(poi.pearson_chi2, 1))
print("Poisson: sum of squares of the deviance residuals =", round(float((r_d ** 2).sum()), 1), "| D  =", round(poi.deviance, 1))
print("Pearson residuals: mean =", round(float(r_p.mean()), 3), "| standard deviation =", round(float(r_p.std()), 3), "(expected: about 1 if the model is correct)")
print("share of |Pearson residuals| > 2:", round(float((np.abs(r_p) > 2).mean()), 3), "(expected for a normal distribution: about 0.046)")
```
<!--output-->
```text
Poisson: sum of squares of the Pearson residuals  = 6774.2 | X² = 6774.2
Poisson: sum of squares of the deviance residuals = 6293.0 | D  = 6293.0
Pearson residuals: mean = -0.0 | standard deviation = 1.84 (expected: about 1 if the model is correct)
share of |Pearson residuals| > 2: 0.175 (expected for a normal distribution: about 0.046)
```

The two sums of squares reproduce exactly $X^2=6{,}774.2$ and $D=6{,}293.0$. The standard deviation of the Pearson residuals is **1.84** instead of 1 (it is $\sqrt{\hat\phi}=\sqrt{3.40}$), and 17.5% of them exceed 2 in absolute value, against about 4.6% for a normal distribution: the residuals are far too dispersed, which confirms the overdispersion seen in 2.3.3.

**The problem with discrete data.** For a 0/1 or a count, the Pearson and deviance residuals take **discrete** values: even with the right model, their plot does not look like a normal cloud. We then use the **randomized quantile residuals** of Dunn and Smyth (1996), which have a remarkable property: if the model is correct, they follow **exactly** a standard normal distribution, whatever the family.

> 📐 **Construction.** Let $F_i$ be the cumulative distribution function predicted by the model for observation $i$ (Poisson with mean $\hat\mu_i$, and so on). If $Y_i$ is continuous and the model is correct, $U_i=F_i(Y_i)$ follows a uniform distribution on $[0,1]$ (this is the **probability integral transform**), and $\Phi^{-1}(U_i)$ follows a standard normal distribution ($\Phi$: normal cumulative distribution function). If $Y_i$ is discrete, $F_i(Y_i)$ is not uniform (it takes separate, isolated values); we **randomize**: draw $U_i$ uniformly in the interval $\big[F_i(y_i-1),\,F_i(y_i)\big]$ (the step of the cumulative distribution function at the point $y_i$), then set $r_i=\Phi^{-1}(U_i)$. If the model is correct, $U_i$ is uniform and $r_i\sim\mathcal N(0,1)$.

Let us apply them to our four models: logistic regression, Poisson regression, the negative binomial, Gamma regression. If the model is good, the plot of "theoretical quantiles against observed quantiles" (QQ plot) follows the diagonal.

```python hide
rng = np.random.default_rng(44)

def quantile_residuals(u_low, u_high):
    u = rng.uniform(u_low, u_high)
    return stats.norm.ppf(np.clip(u, 1e-12, 1 - 1e-12))

y_b = customers["repurchase_12m"].to_numpy()
p_b = logi.fittedvalues.to_numpy()
rq_logi = quantile_residuals(np.where(y_b == 1, 1 - p_b, 0.0), np.where(y_b == 1, 1.0, 1 - p_b))

y_c = customers["orders_per_year"].to_numpy()
mu_p = poi.fittedvalues.to_numpy()
rq_poi = quantile_residuals(stats.poisson.cdf(y_c - 1, mu_p), stats.poisson.cdf(y_c, mu_p))

nbm = smf.negativebinomial("orders_per_year ~ age + channel + welcome_offer", customers).fit(disp=0)
a_nb, mu_nb = float(nbm.params["alpha"]), np.asarray(nbm.predict())
n_nb, p_nb = 1 / a_nb, (1 / a_nb) / ((1 / a_nb) + mu_nb)
rq_nb = quantile_residuals(stats.nbinom.cdf(y_c - 1, n_nb, p_nb), stats.nbinom.cdf(y_c, n_nb, p_nb))

y_g = buyers["annual_spend"].to_numpy()
mu_g = gam.fittedvalues.to_numpy()
u_g = stats.gamma.cdf(y_g, a=1 / gam.scale, scale=mu_g * gam.scale)
rq_gam = stats.norm.ppf(np.clip(u_g, 1e-12, 1 - 1e-12))

# Even the model with NO variable (constant probability) gives "perfect" quantile residuals for a 0/1
p_null = np.full(len(y_b), y_b.mean())
rq_null = quantile_residuals(np.where(y_b == 1, 1 - p_null, 0.0), np.where(y_b == 1, 1.0, 1 - p_null))

summary = []
for name, r in [("logistic", rq_logi), ("logistic with no variable", rq_null), ("Poisson", rq_poi), ("negative binomial", rq_nb), ("Gamma", rq_gam)]:
    summary.append({"model": name, "mean": r.mean(), "std dev": r.std(), "share of |r| > 2": (np.abs(r) > 2).mean(),
                    "p (Kolmogorov-Smirnov)": stats.kstest(r, "norm").pvalue})
print(pd.DataFrame(summary).round(3).to_string(index=False))

fig, axes = plt.subplots(1, 4, figsize=(14, 3.7), sharex=True, sharey=True)
BLUE, ORANGE = "#2a78d6", "#eb6834"
for ax, (name, r, c) in zip(axes, [("logistic", rq_logi, BLUE), ("Poisson", rq_poi, ORANGE), ("negative binomial", rq_nb, BLUE), ("Gamma", rq_gam, BLUE)]):
    r = np.sort(r)
    theo = stats.norm.ppf((np.arange(1, len(r) + 1) - 0.5) / len(r))
    ax.plot(theo, r, ".", color=c, ms=3)
    ax.plot([-4, 4], [-4, 4], color="#52514e", lw=1)
    ax.set_title(name); ax.set_xlabel("quantiles of the normal distribution")
axes[0].set_ylabel("randomized quantile residuals")
axes[0].set_xlim(-4, 4); axes[0].set_ylim(-4, 4)
plt.tight_layout()
plt.savefig("figures/ch02-quantile-residuals.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
                    model   mean  std dev  share of |r| > 2  p (Kolmogorov-Smirnov)
                 logistic  0.010    1.009             0.048                   0.896
logistic with no variable -0.020    1.008             0.040                   0.257
                  Poisson -0.148    1.675             0.228                   0.000
        negative binomial  0.004    0.991             0.045                   0.849
                    Gamma  0.087    0.833             0.023                   0.000
figure saved
```

![QQ plots of the randomized quantile residuals for four models. If the model is correct, the points follow the diagonal. The Poisson model (orange) departs from it clearly; the Gamma model departs from it too, in the lower tail.](figures/ch02-quantile-residuals.png)

Let us read the summary statistics and the QQ plots.

- **Poisson**: standard deviation of the residuals 1.68, 22.8% of residuals beyond $\pm2$ (4.6% expected), a Kolmogorov-Smirnov p-value of zero. The curve is clearly steeper than the diagonal: the residuals are too dispersed, the model underestimates the variability.
- **Negative binomial**: mean 0.004, standard deviation 0.991, 4.5% beyond $\pm2$, $p=0.85$: the residuals are **indistinguishable from a normal distribution**. The family is suitable.
- **Gamma**: standard deviation 0.83 and a p-value of zero. The curve is flat in the lower tail (the residuals do not go below about $-1.6$) and too high at the end of the upper tail. The Gamma model with a coefficient of variation of 1 expects many small amounts, whereas the annual spend of a buyer is worth at least one order, and an order is rarely very small. The predicted **means** are good (we saw this in 2.3.4), but the **shape** of the distribution is wrong: Gamma regression remains valid for estimating the effect of the variables on the mean (it is a quasi-likelihood method), but it should not be used to simulate spending or to compute prediction intervals. Section 2.6 offers a more suitable model.
- **Logistic**: standard deviation 1.009, $p=0.90$. **Careful: this result proves nothing.** For a 0/1 outcome, the randomized quantile residuals are normal as soon as the *average* probability is correct: the model **with no variable at all** also gives perfect residuals (standard deviation 1.008, $p=0.26$). For a binary response, the QQ plot detects nothing; look at the calibration, the Hosmer-Lemeshow test and the binned residuals (2.4.4).

### 2.4.4 Measuring goodness of fit

**Overdispersion.** For a count model, we already have an indicator: Pearson's $X^2/\text{df}$ should be close to 1. For the negative binomial, the variance is $\mu+\alpha\mu^2$; so we compute $X^2$ with that variance.

```python hide
x2_nb = np.sum((y_c - mu_nb) ** 2 / (mu_nb + a_nb * mu_nb ** 2))
df_nb = len(y_c) - len(nbm.params) + 1          # the alpha parameter is left out of the count of coefficients
print("Poisson          : X²/df =", round(poi.pearson_chi2 / poi.df_resid, 3))
print("negative binomial: X²/df =", round(float(x2_nb / df_nb), 3))
```
<!--output-->
```text
Poisson          : X²/df = 3.396
negative binomial: X²/df = 1.044
```

The ratio is **3.40** for Poisson (well above 1: overdispersion) and **1.04** for the negative binomial: with the right form of variance, the dispersion is correctly described.

**The Hosmer-Lemeshow test for logistic regression.** For individual 0/1 data, we group the customers into classes of predicted probability (ten classes of equal size) and compare, in each class $k$, the observed number of "yes" $O_k$ with the expected number $E_k=\sum_{i\in k}\hat p_i$. The statistic
$$HL=\sum_{k=1}^{g}\frac{(O_k-E_k)^2}{E_k\,(1-\bar p_k)}\ \approx\ \chi^2_{g-2}$$
(where $\bar p_k=E_k/n_k$ is the mean probability of the class) is large if the model is poorly calibrated. It is the formal version of the calibration curve of section 2.2.8.

```python hide-code
def hosmer_lemeshow(y, p, g=10):
    classes = pd.qcut(p, g, labels=False, duplicates="drop")
    d = pd.DataFrame({"y": y, "p": p, "k": classes}).groupby("k").agg(O=("y", "sum"), E=("p", "sum"), n=("y", "size"))
    d["pbar"] = d["E"] / d["n"]
    hl = (((d["O"] - d["E"]) ** 2) / (d["E"] * (1 - d["pbar"]))).sum()
    df = len(d) - 2
    return hl, df, stats.chi2.sf(hl, df), d

hl, df, p_hl, tab = hosmer_lemeshow(customers["repurchase_12m"].to_numpy(), logi.fittedvalues.to_numpy())
print(f"repurchase model: HL = {hl:.2f} on {df} df, p = {p_hl:.3f}")

# A misspecified model: browsing sessions (simulated), hump-shaped effect of the duration but a model that is linear on the logit
sessions = pd.read_csv("data/ch02-sessions.csv")
linear = smf.glm("purchase ~ duration_min", sessions, family=sm.families.Binomial()).fit()
hump = smf.glm("purchase ~ duration_min + I(duration_min**2)", sessions, family=sm.families.Binomial()).fit()
for name, res in [("linear on the logit", linear), ("with quadratic term", hump)]:
    hl_s, df_s, p_s, _ = hosmer_lemeshow(sessions["purchase"].to_numpy(), res.fittedvalues.to_numpy())
    print(f"sessions, {name:20s}: HL = {hl_s:6.2f} on {df_s} df, p = {p_s:.4f} | AIC = {res.aic:.1f}")
```
<!--output-->
```text
repurchase model: HL = 6.15 on 8 df, p = 0.631
sessions, linear on the logit : HL = 243.18 on 8 df, p = 0.0000 | AIC = 1960.3
sessions, with quadratic term : HL =  54.33 on 8 df, p = 0.0000 | AIC = 1787.7
```

For the repurchase model, $HL=6.15$ on 8 degrees of freedom ($p=0.63$): nothing points to poor calibration, which confirms our reading of the calibration curve in 2.2.8. For the browsing sessions, on the contrary, the model that is linear on the logit is overwhelmingly rejected ($HL=243$, AIC $=1{,}960.3$). Adding a quadratic term improves things a lot (HL falls to 54.3 and the AIC to 1,787.7, that is, **173 points** less), but the test still rejects: the quadratic model is **not enough** either. A test that rejects says "something is wrong", not "what": let us look at the plot.

**The binned residual plot.** To **see** what the test detects, we group the sessions into duration bins and compare, for each bin, the observed purchase frequency with the one predicted by the linear model.

```python hide
bins = pd.cut(sessions["duration_min"], bins=[0, 3, 5, 7, 9, 11, 13, 15, 18, 22, 40])
g = sessions.assign(p_lin=linear.fittedvalues, p_hump=hump.fittedvalues, bin=bins).groupby("bin", observed=True).agg(
    duration=("duration_min", "mean"), observed=("purchase", "mean"), p_linear=("p_lin", "mean"), p_hump=("p_hump", "mean"), n=("purchase", "size"))
print(g.round(3).to_string())

fig, ax = plt.subplots(figsize=(7.2, 4.2))
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
ax.plot(g["duration"], g["observed"], "o", color="#52514e", label="observed frequency (per bin)")
ax.plot(g["duration"], g["p_linear"], "-", color=ORANGE, lw=2, label="model linear on the logit")
ax.plot(g["duration"], g["p_hump"], "-", color=BLUE, lw=2, label="with quadratic term")
ax.set_xlabel("session duration (minutes)"); ax.set_ylabel("purchase probability")
ax.set_title("A misspecified model shows in the binned residuals"); ax.legend(frameon=False, fontsize=9)
plt.tight_layout()
plt.savefig("figures/ch02-binned-residuals.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
          duration  observed  p_linear  p_hump    n
bin                                                
(0, 3]       2.265     0.189     0.630   0.174   37
(3, 5]       4.240     0.333     0.584   0.343  114
(5, 7]       6.113     0.381     0.539   0.489  231
(7, 9]       8.100     0.650     0.490   0.581  240
(9, 11]     10.051     0.740     0.443   0.600  223
(11, 13]    11.930     0.566     0.398   0.553  182
(13, 15]    14.071     0.320     0.350   0.422  147
(15, 18]    16.367     0.140     0.301   0.226  171
(18, 22]    19.996     0.079     0.232   0.037  101
(22, 40]    26.831     0.019     0.139   0.001   54
figure saved
```

![Observed purchase frequency by session duration bin (points), model linear on the logit (orange) and model with a quadratic term (blue). The linear model misses the hump; the quadratic term captures it better, but not perfectly.](figures/ch02-binned-residuals.png)

The linear model (orange) predicts a purchase probability that **decreases** with duration, whereas the observed frequencies rise until about 10 minutes and then come back down: it predicts 0.63 for 2-minute sessions (observed: 0.19) and 0.44 around 10 minutes (observed: 0.74). The binned residuals draw a clear structure (negative, then positive, then negative): this is the signature of a **wrong choice of functional form**. The quadratic term (blue) captures the hump, but not perfectly: it underestimates the top (0.60 predicted, 0.74 observed at 10 minutes) and goes too low in the tail (0.001 predicted against 0.019 observed beyond 22 minutes). A parabola on the logit falls too fast: we need a more flexible shape, that of generalized additive models (section 2.5).

### 2.4.5 Comparing non-nested models: AIC and BIC

The likelihood ratio test is valid only for nested models. To compare arbitrary models (for example Poisson and negative binomial, or two different sets of variables), we use **information criteria**, which penalize the likelihood by the number of parameters $k$:
$$\mathrm{AIC}=-2\ell+2k,\qquad \mathrm{BIC}=-2\ell+k\log n.$$
The **smaller** the value, the better. The BIC penalizes complexity more heavily as soon as $n>7$, and leads to more parsimonious models. They measure only the *relative* quality of the models compared: the best of a list of bad models is still a bad model (hence the importance of the residuals).

```python hide-code
formulas = {
    "no variable": "repurchase_12m ~ 1",
    "+ offer": "repurchase_12m ~ welcome_offer",
    "+ offer + age": "repurchase_12m ~ welcome_offer + age",
    "+ offer + age + channel": "repurchase_12m ~ welcome_offer + age + channel",
    "+ offer × channel (interactions)": "repurchase_12m ~ welcome_offer * channel + age",
}
rows = []
fits = {}
for name, f in formulas.items():
    r = smf.glm(f, customers, family=sm.families.Binomial()).fit()
    fits[name] = r
    rows.append({"model": name, "parameters": len(r.params), "deviance": r.deviance, "AIC": r.aic, "BIC": r.bic_llf})
res = pd.DataFrame(rows)
res["ΔAIC"] = res["AIC"] - res["AIC"].min()
res["ΔBIC"] = res["BIC"] - res["BIC"].min()
print(res.round(1).to_string(index=False))
delta_inter = fits["+ offer + age + channel"].deviance - fits["+ offer × channel (interactions)"].deviance
print(f"\nlikelihood ratio test for the 2 interactions: difference in deviance = {delta_inter:.2f}, p = {stats.chi2.sf(delta_inter, 2):.3f}")
```
<!--output-->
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

```python hide
infl = logi.get_influence()
leverage = infl.hat_matrix_diag
cook = infl.cooks_distance[0]
print("mean leverage =", round(float(leverage.mean()), 4), "(= p/n =", round(5 / len(customers), 4), ") | maximum leverage =", round(float(leverage.max()), 4))
print("maximum Cook's distance =", round(float(cook.max()), 4), "| usual threshold 4/n =", round(4 / len(customers), 4), "| customers above the threshold:", int((cook > 4 / len(customers)).sum()))
worst = customers.loc[int(np.argmax(cook)), ["age", "acquisition_channel", "welcome_offer", "repurchase_12m"]]
print("most influential customer:", worst.to_dict())
print("predicted repurchase probability for this customer:", round(float(logi.fittedvalues.iloc[int(np.argmax(cook))]), 3))
```
<!--output-->
```text
mean leverage = 0.0025 (= p/n = 0.0025 ) | maximum leverage = 0.0076
maximum Cook's distance = 0.0023 | usual threshold 4/n = 0.002 | customers above the threshold: 3
most influential customer: {'age': 68, 'acquisition_channel': 'Shop', 'welcome_offer': 0, 'repurchase_12m': 1}
predicted repurchase probability for this customer: 0.386
```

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
