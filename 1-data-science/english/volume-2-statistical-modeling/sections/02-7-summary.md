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

```python hide
customers = pd.read_csv("data/customers.csv")
customers["channel"] = pd.Categorical(customers["acquisition_channel"], categories=["Shop", "Social", "Website"])

# (1) repurchase: logistic (truth on the logit scale, channel relative to the shop)
logi = smf.glm("repurchase_12m ~ welcome_offer + age + channel", customers, family=sm.families.Binomial()).fit()
# (2) number of orders: negative binomial (log of the mean)
nbm = smf.negativebinomial("orders_per_year ~ welcome_offer + age + channel", customers).fit(disp=0)
# (3) mean spend of all customers: Tweedie p = 1.45 (log of the mean)
twd = smf.glm("annual_spend ~ welcome_offer + age + channel", customers, family=sm.families.Tweedie(var_power=1.45, link=sm.families.links.Log())).fit(scale="X2")

truth = {
    "repurchase (logit)": (logi, {"welcome_offer": 0.55, "age": -0.015, "channel[T.Social]": -0.30, "channel[T.Website]": -0.30}),
    "orders (log mean)": (nbm, {"welcome_offer": 0.0, "age": -0.005, "channel[T.Social]": -0.05, "channel[T.Website]": 0.10}),
    "spend (log mean)": (twd, {"welcome_offer": 0.0, "age": 0.003, "channel[T.Social]": -0.39, "channel[T.Website]": -0.07}),
}
rows = []
for name, (res, true_values) in truth.items():
    for param, v in true_values.items():
        est, se = float(res.params[param]), float(res.bse[param])
        rows.append({"model": name, "parameter": param, "estimate": est, "std error": se, "truth": v, "gap (in std errors)": (est - v) / se})
print(pd.DataFrame(rows).round(3).to_string(index=False))
print()
print("alpha (negative binomial):", round(float(nbm.params["alpha"]), 3), "| 95% CI:", nbm.conf_int().loc["alpha"].round(3).tolist())
# Gaps of the "orders" model: do the means by channel agree with the programmed truth?
var_f = 0.22 ** 2 + 0.10 ** 2 + 2 * 0.22 * 0.10 * 0.3                          # variance of 0.22 F1 + 0.10 F2
channel_effect = {"Shop": 0.05, "Social": 0.0, "Website": 0.15}
rows = []
for channel, e in channel_effect.items():
    g = customers[customers["channel"] == channel]["orders_per_year"]
    ages = customers.loc[customers["channel"] == channel, "age"]
    expected = np.exp(1.25 + e + var_f / 2) * np.mean(np.exp(-0.005 * (ages - 36)))   # E[N] under the programmed truth
    rows.append({"channel": channel, "customers": len(g), "expected orders": expected, "observed orders": g.mean(),
                 "gap (in std errors of the mean)": (g.mean() - expected) / (g.std() / np.sqrt(len(g)))})
print()
print(pd.DataFrame(rows).round(3).to_string(index=False))
print()
print("expected heterogeneity: (1 + 0.5) × (1 + relative variance of exp(0.22 F1 + 0.10 F2)) - 1 =", round((1 + 0.5) * np.exp(0.22 ** 2 + 0.10 ** 2 + 2 * 0.22 * 0.10 * 0.3) - 1, 3))
```
<!--output-->
```text
             model          parameter  estimate  std error  truth  gap (in std errors)
repurchase (logit)      welcome_offer     0.493      0.091  0.550               -0.624
repurchase (logit)                age    -0.015      0.004 -0.015               -0.114
repurchase (logit)  channel[T.Social]    -0.463      0.116 -0.300               -1.411
repurchase (logit) channel[T.Website]    -0.168      0.120 -0.300                1.106
 orders (log mean)      welcome_offer    -0.016      0.041  0.000               -0.379
 orders (log mean)                age    -0.001      0.002 -0.005                1.938
 orders (log mean)  channel[T.Social]    -0.176      0.052 -0.050               -2.430
 orders (log mean) channel[T.Website]     0.015      0.053  0.100               -1.597
  spend (log mean)      welcome_offer    -0.014      0.051  0.000               -0.277
  spend (log mean)                age     0.008      0.002  0.003                2.112
  spend (log mean)  channel[T.Social]    -0.555      0.064 -0.390               -2.570
  spend (log mean) channel[T.Website]    -0.151      0.064 -0.070               -1.270

alpha (negative binomial): 0.584 | 95% CI: [0.528, 0.639]

channel  customers  expected orders  observed orders  gap (in std errors of the mean)
   Shop        504            3.818            4.137                            1.930
 Social        816            3.620            3.464                           -1.293
Website        680            4.219            4.197                           -0.154

expected heterogeneity: (1 + 0.5) × (1 + relative variance of exp(0.22 F1 + 0.10 F2)) - 1 = 0.611
```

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
