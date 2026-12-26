## 2.2 Logistic regression

> 💡 **Intuition.** The owner sends a welcome voucher to half of her new customers, drawn at random. Twelve months later, she observes a single bit of information for each customer: did they **buy again** (1) or not (0)? She wants to know by how much the offer raises the chances of a repurchase, and how the other characteristics (age, acquisition channel, satisfaction) contribute. Logistic regression models the **probability** of buying again, but not directly: it models a transformation of that probability, the logarithm of the **odds**, which lives on the whole real line and lends itself to a linear model.

### 2.2.1 From probability to odds

If an event has probability $p$, its **odds** are $\dfrac{p}{1-p}$: the ratio between the chances that the event happens and the chances that it does not. A probability of $0.75$ gives odds of $3$ ("three to one"). The **logit** is the logarithm of the odds: $\operatorname{logit}(p)=\log\dfrac{p}{1-p}$.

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

customers = pd.read_csv("data/customers.csv")
customers["channel"] = pd.Categorical(customers["acquisition_channel"], categories=["Shop", "Social", "Website"])  # reference: Shop
```

```python hide-code
p = np.array([0.05, 0.10, 0.25, 0.50, 0.60, 0.75, 0.90, 0.95])
tab = pd.DataFrame({"probability p": p, "odds p/(1-p)": p / (1 - p), "logit = log(odds)": np.log(p / (1 - p))})
print(tab.round(3).to_string(index=False))
```
<!--output-->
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

```python hide-code
beta = 0.5                     # an effect of +0.5 on the logit: OR = exp(0.5) ≈ 1.65
p0 = np.array([0.02, 0.10, 0.30, 0.50, 0.70, 0.90, 0.98])
p1 = expit(np.log(p0 / (1 - p0)) + beta)
print("OR =", round(float(np.exp(beta)), 3))
print(pd.DataFrame({"p before": p0, "p after": p1, "gain (points)": 100 * (p1 - p0)}).round(3).to_string(index=False))
```
<!--output-->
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

```python hide
crosstab = pd.crosstab(customers["welcome_offer"], customers["repurchase_12m"])
print(crosstab)
without, with_ = crosstab.loc[0], crosstab.loc[1]
p_without, p_with = without[1] / without.sum(), with_[1] / with_.sum()
odds_without, odds_with = without[1] / without[0], with_[1] / with_[0]
print()
print(f"without the offer: {p_without:.4f} bought again | odds = {odds_without:.4f} | logit = {np.log(odds_without):.4f}")
print(f"with the offer   : {p_with:.4f} bought again | odds = {odds_with:.4f} | logit = {np.log(odds_with):.4f}")
print(f"odds ratio (a*d)/(b*c) = {odds_with / odds_without:.4f} | log = {np.log(odds_with / odds_without):.4f}")
print(f"risk difference = {p_with - p_without:.4f} | relative risk = {p_with / p_without:.4f}")

m_offer = smf.glm("repurchase_12m ~ welcome_offer", customers, family=sm.families.Binomial()).fit()
print()
print(m_offer.params.round(4).to_string())
print("exp(coefficient of the offer) =", round(float(np.exp(m_offer.params["welcome_offer"])), 4))
```
<!--output-->
```text
repurchase_12m    0    1
welcome_offer           
0               544  441
1               437  578

without the offer: 0.4477 bought again | odds = 0.8107 | logit = -0.2099
with the offer   : 0.5695 bought again | odds = 1.3227 | logit = 0.2796
odds ratio (a*d)/(b*c) = 1.6316 | log = 0.4895
risk difference = 0.1217 | relative risk = 1.2719

Intercept       -0.2099
welcome_offer    0.4895
exp(coefficient of the offer) = 1.6316
```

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

```python hide
print("log-likelihood:", round(model.llf, 2), "| deviance:", round(model.deviance, 2), "| AIC:", round(model.aic, 2), "| n =", int(model.nobs))
```
<!--output-->
```text
log-likelihood: -1355.42 | deviance: 2710.83 | AIC: 2720.83 | n = 2000
```

Reading line by line (the coefficients are log-odds):

- `welcome_offer`: $+0.493$ (standard error 0.091, $z=5.42$): the offer clearly raises the odds of buying again.
- `channel[T.Social]`: $-0.463$ ($z=-4.01$): at a given age and offer, customers acquired through social media buy again less than those of the shop.
- `channel[T.Website]`: $-0.168$ ($p=0.161$): we cannot tell the website from the shop.
- `age`: $-0.0155$ per year ($z=-3.56$): older customers buy again a little less.
- `Intercept`: $0.5885$ is the logit of a shop customer, without the offer, **aged 0**: a meaningless extrapolation (it would help to *center* age, for example by subtracting 36).

Three numbers summarize the overall fit: the log-likelihood $-1{,}355.42$, the deviance $2{,}710.83$ and the AIC $2{,}720.83$. Notice that, for binary data, the deviance is exactly $-2\ell=2\times1{,}355.42$ (the log-likelihood of the saturated model is 0), and that the AIC is $-2\ell+2k=2{,}710.83+2\times5=2{,}720.83$ with $k=5$ parameters. We will come back to the deviance in section 2.4.

The coefficients are **log-odds**, which do not say much to anyone. We convert them into odds ratios, with their 95% confidence interval (take the exponential of the bounds of the coefficient's interval).

```python hide-code
ci = model.conf_int()
ratios = pd.DataFrame({"OR": np.exp(model.params), "CI95 low": np.exp(ci[0]), "CI95 high": np.exp(ci[1]), "p-value": model.pvalues})
print(ratios.round(3).to_string())
print()
print("OR for +10 years of age:", round(float(np.exp(10 * model.params["age"])), 3))
```
<!--output-->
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

```python hide
from patsy import dmatrices

Y, X = dmatrices("repurchase_12m ~ welcome_offer + age + channel", customers, return_type="dataframe")
r = irls(X.to_numpy(), Y.to_numpy().ravel(), "binomial")
comparison = pd.DataFrame({
    "coef (our IRLS)": r["beta"], "coef (statsmodels)": model.params.to_numpy(),
    "se (our IRLS)": np.sqrt(np.diag(r["cov"])), "se (statsmodels)": model.bse.to_numpy(),
}, index=X.columns)
print(comparison.round(6).to_string())
print()
print("iterations of our IRLS:", r["iterations"], "| largest gap on the coefficients:", f"{np.max(np.abs(r['beta'] - model.params.to_numpy())):.2e}")
print("largest gap on the standard errors:", f"{np.max(np.abs(np.sqrt(np.diag(r['cov'])) - model.bse.to_numpy())):.2e}")
```
<!--output-->
```text
                    coef (our IRLS)  coef (statsmodels)  se (our IRLS)  se (statsmodels)
Intercept                  0.588499            0.588499       0.185372          0.185372
channel[T.Social]         -0.462955           -0.462955       0.115509          0.115509
channel[T.Website]        -0.167719           -0.167719       0.119619          0.119619
welcome_offer              0.493258            0.493258       0.090953          0.090953
age                       -0.015498           -0.015498       0.004351          0.004351

iterations of our IRLS: 5 | largest gap on the coefficients: 3.13e-14
largest gap on the standard errors: 4.44e-09
```

The two methods give the **same coefficients** (largest gap of the order of $10^{-14}$) and the **same standard errors** (largest gap of the order of $10^{-9}$), after only 5 iterations. Our little program, written from the theory of section 2.1, therefore faithfully reproduces what the software does: there is no magic behind `.fit()`. The standard errors come from the matrix $(X^\top WX)^{-1}$ computed at the final point.

> 📐 **A property of the canonical link.** For logistic regression, the score equation (2.1.5) simplifies: since $\frac{\partial\mu_i}{\partial\eta_i}=p_i(1-p_i)=V(p_i)$, we get $\sum_i(y_i-\hat p_i)\,x_{ij}=0$ for each column $x_j$, including the column of 1s. Two consequences: (1) the sum of the predicted probabilities equals the number of "yes" observed; (2) the residuals $y_i-\hat p_i$ are **orthogonal** to each explanatory variable. Let us check.

```python hide
residuals = customers["repurchase_12m"] - model.fittedvalues
print("sum of the residuals (y - p̂)             :", round(float(residuals.sum()), 8))
print("sum of the p̂ =", round(float(model.fittedvalues.sum()), 3), "| number of 1s observed =", int(customers["repurchase_12m"].sum()))
for col in ["welcome_offer", "age"]:
    print(f"sum of the residuals × {col:18s}:", round(float((residuals * customers[col]).sum()), 6))
```
<!--output-->
```text
sum of the residuals (y - p̂)             : 0.0
sum of the p̂ = 1019.0 | number of 1s observed = 1019
sum of the residuals × welcome_offer     : 0.0
sum of the residuals × age               : 0.0
```

The sums of residuals are zero (up to rounding) and the sum of the predicted probabilities, $1{,}019$, is **exactly** the number of customers who bought again. This is an excellent checking habit: if, after a logistic fit **with an intercept**, these two numbers differ, the algorithm has not converged.

### 2.2.6 Probabilities and marginal effects

An odds ratio says "by how much the odds are multiplied"; but the owner wants to know *by how many percentage points* the offer raises the probability of buying again. There are two ways to answer.

**For a given profile.** Take a 36-year-old customer acquired through social media, with or without the offer.

```python hide
profile = pd.DataFrame({"welcome_offer": [0, 1], "age": [36, 36],
                        "channel": pd.Categorical(["Social", "Social"], categories=["Shop", "Social", "Website"])})
p_profile = model.predict(profile)
b = model.params
by_hand = expit(b["Intercept"] + b["channel[T.Social]"] + 36 * b["age"] + b["welcome_offer"] * np.array([0, 1]))
print("predicted probabilities (without, with the offer):", p_profile.round(4).to_numpy(), "| by hand:", by_hand.round(4))
print("gain in percentage points for this profile       :", round(100 * float(p_profile.iloc[1] - p_profile.iloc[0]), 2))
```
<!--output-->
```text
predicted probabilities (without, with the offer): [0.3936 0.5152] | by hand: [0.3936 0.5152]
gain in percentage points for this profile       : 12.17
```

**On average over all customers** (average marginal effect). For *each* customer, we compute their predicted probability as if they had the offer, then as if they did not, and average the difference. Since the offer was **assigned at random**, this quantity directly estimates the average causal effect of the offer on the probability of buying again.

```python hide
with_offer = customers.assign(welcome_offer=1)
without_offer = customers.assign(welcome_offer=0)
average_effect = (model.predict(with_offer) - model.predict(without_offer)).mean()
print(f"average marginal effect of the offer (model): {100 * average_effect:.2f} points")
print(f"raw difference in repurchase rates          : {100 * (p_with - p_without):.2f} points")

# average marginal effect of age: +1 year
age_effect = (model.predict(customers.assign(age=customers["age"] + 1)) - model.predict(customers)).mean()
print(f"average marginal effect of one more year    : {100 * age_effect:.3f} points  (that is, {100 * 10 * age_effect:.2f} points for 10 years)")

# check with the statsmodels function (Logit model)
logit = smf.logit("repurchase_12m ~ welcome_offer + age + channel", customers).fit(disp=0)
print()
print(logit.get_margeff(at="overall", dummy=True).summary_frame().round(4).to_string())
```
<!--output-->
```text
average marginal effect of the offer (model): 12.07 points
raw difference in repurchase rates          : 12.17 points
average marginal effect of one more year    : -0.376 points  (that is, -3.76 points for 10 years)

                     dy/dx  Std. Err.       z  Pr(>|z|)  Conf. Int. Low  Cont. Int. Hi.
channel[T.Social]  -0.1126     0.0277 -4.0625    0.0000         -0.1669         -0.0583
channel[T.Website] -0.0405     0.0287 -1.4108    0.1583         -0.0967          0.0158
welcome_offer       0.1207     0.0220  5.4768    0.0000          0.0775          0.1640
age                -0.0038     0.0010 -3.6063    0.0003         -0.0058         -0.0017
```

For this profile (social media, 36 years old), the offer takes the probability of buying again from 39.4% to 51.5%, a gain of **12.2 points** (the hand calculation matches `predict`). On average over the 2,000 customers, the marginal effect of the offer is **12.07 points**, very close to the raw difference in rates (12.17 points): this is to be expected, since the offer was drawn at random. The `get_margeff` function of `statsmodels` gives the same figure (0.1207) with a confidence interval of **7.8 to 16.4 points**. As for age, one more year reduces the probability of buying again by about **0.38 points** on average (0.0038 in the `statsmodels` table), or about 3.8 points for ten years. Note that these effects, expressed in points, are **averages**: they vary from one customer to another (2.2.2).

> 💡 **Why the raw difference and the model's effect are close.** When the treatment is assigned at random, it is (on average) independent of age and channel: adjusting for these variables sharpens the estimate, but does not move it much. In an **observational** study (where the customers choose), the two figures could be very different; that is the subject of chapter 7 (causal inference).

### 2.2.7 Using more information: the survey scores

For about 60% of the customers, we have two scores from the satisfaction questionnaire: `product_score` (mean of questions 1 to 4) and `service_score` (questions 5 to 8). Let us add them to the model, **on the respondents only** (the customers who did not answer have no scores).

```python hide
survey = pd.read_csv("data/satisfaction_survey.csv")
survey["product_score"] = survey[["q1", "q2", "q3", "q4"]].mean(axis=1)
survey["service_score"] = survey[["q5", "q6", "q7", "q8"]].mean(axis=1)
respondents = customers.merge(survey[["customer_id", "product_score", "service_score"]], on="customer_id")

m_base = smf.glm("repurchase_12m ~ welcome_offer + age + channel", respondents, family=sm.families.Binomial()).fit()
m_rich = smf.glm("repurchase_12m ~ welcome_offer + age + channel + product_score + service_score", respondents,
                 family=sm.families.Binomial()).fit()
ci = m_rich.conf_int()
print(pd.DataFrame({"coef": m_rich.params, "OR": np.exp(m_rich.params), "CI95 low": np.exp(ci[0]), "CI95 high": np.exp(ci[1]),
                    "p": m_rich.pvalues}).round(3).to_string())
print()
print("respondents:", int(m_rich.nobs), "| AIC of the base model:", round(m_base.aic, 1), "| AIC of the model with scores:", round(m_rich.aic, 1))
print("standard deviations of the scores:", respondents[["product_score", "service_score"]].std().round(2).to_dict())
print("OR of the offer, on these same respondents: without the scores =", round(float(np.exp(m_base.params["welcome_offer"])), 3), "| with the scores =", round(float(np.exp(m_rich.params["welcome_offer"])), 3))
```
<!--output-->
```text
                     coef     OR  CI95 low  CI95 high      p
Intercept          -3.626  0.027     0.010      0.069  0.000
channel[T.Social]  -0.474  0.622     0.458      0.845  0.002
channel[T.Website] -0.244  0.783     0.570      1.075  0.131
welcome_offer       0.607  1.834     1.442      2.334  0.000
age                -0.018  0.983     0.971      0.994  0.003
product_score       0.764  2.148     1.781      2.589  0.000
service_score       0.420  1.522     1.285      1.803  0.000

respondents: 1212 | AIC of the base model: 1652.3 | AIC of the model with scores: 1545.2
standard deviations of the scores: {'product_score': 0.69, 'service_score': 0.73}
OR of the offer, on these same respondents: without the scores = 1.749 | with the scores = 1.834
```

On the 1,212 respondents, both scores are strongly associated with repurchase: one more point on the **product score** multiplies the odds by **2.15** (from 1.78 to 2.59), one more point on the **service score** by **1.52** (from 1.29 to 1.80). Since the scores do not have the same spread (standard deviations 0.69 and 0.73), let us compare them per standard deviation: $e^{0.764\times0.69}\approx1.69$ for the products, $e^{0.420\times0.73}\approx1.36$ for the service. Both matter, with an edge for the quality of the products. The AIC drops from 1,652.3 to 1,545.2: the gain is considerable (more than 100 points).

One instructive detail: the OR of the offer goes from **1.749** (without the scores) to **1.834** (with the scores), even though the offer is drawn at random and is therefore not correlated with the scores: no confounding bias can explain this change. This is a classical phenomenon, the **non-collapsibility** of the odds ratio: when you add to the model a variable that predicts the outcome well, the OR of the treatment variable changes, even without confounding, because you go from an OR *averaged over the population* to an OR *conditional on the scores*. This does not happen with differences in probabilities or with the coefficients of a linear regression. One more reason to prefer marginal effects in percentage points when you communicate.

### 2.2.8 Evaluating a classification model: confusion matrix, ROC, AUC, calibration

A logistic model returns a **probability**. We can use it in two ways: (a) as a **score** to rank customers (whom should we contact first?), (b) as a **decision rule**: we predict "buys again" if $\hat p$ exceeds a threshold. The two are judged differently.

**Confusion matrix.** At a given threshold, we compare the prediction (0/1) with the actual outcome.

```python hide
y = respondents["repurchase_12m"].to_numpy()
score = m_rich.fittedvalues.to_numpy()

def confusion(y, score, threshold):
    pred = (score >= threshold).astype(int)
    tp, fp = int(((pred == 1) & (y == 1)).sum()), int(((pred == 1) & (y == 0)).sum())
    fn, tn = int(((pred == 0) & (y == 1)).sum()), int(((pred == 0) & (y == 0)).sum())
    return tp, fp, fn, tn

for threshold in (0.5, 0.4, 0.6):
    tp, fp, fn, tn = confusion(y, score, threshold)
    print(f"threshold {threshold}: TP={tp} FP={fp} FN={fn} TN={tn} | accuracy={(tp + tn) / len(y):.3f} | "
          f"sensitivity={tp / (tp + fn):.3f} | specificity={tn / (tn + fp):.3f} | precision={tp / (tp + fp):.3f}")
```
<!--output-->
```text
threshold 0.5: TP=406 FP=228 FN=206 TN=372 | accuracy=0.642 | sensitivity=0.663 | specificity=0.620 | precision=0.640
threshold 0.4: TP=512 FP=353 FN=100 TN=247 | accuracy=0.626 | sensitivity=0.837 | specificity=0.412 | precision=0.592
threshold 0.6: TP=270 FP=112 FN=342 TN=488 | accuracy=0.625 | sensitivity=0.441 | specificity=0.813 | precision=0.707
```

Among the 1,212 respondents, 612 bought again (50.5%): a model that always answered "yes" would have an accuracy of 50.5%. At the threshold of 0.5, the matrix gives 406 true positives, 228 false positives, 206 false negatives and 372 true negatives: accuracy 64.2%, sensitivity 66.3% (among those who buy again, 66% are spotted), specificity 62.0%. By **lowering the threshold to 0.4**, we spot more repurchases (sensitivity 83.7%) at the cost of more false alarms (specificity 41.2%); by **raising it to 0.6**, the opposite (sensitivity 44.1%, specificity 81.3%, but a precision of 70.7%). Accuracy stays almost the same (between 62.5% and 64.2%): it is a summary that **hides** the trade-off. The right threshold depends on the cost of each type of error.

**ROC curve and AUC.** Rather than choosing one threshold, we look at **all** thresholds at once: the ROC curve plots sensitivity (true positive rate) against $1-{}$specificity (false positive rate). The **AUC** (*area under the curve*) is the area under this curve. It has a very telling interpretation: it is the **probability that a customer picked at random among those who bought again has a higher score than a customer picked at random among those who did not** (with ties counting for half). Let us check it by computing the AUC in three ways.

```python hide
from sklearn.metrics import roc_auc_score

def auc_pairs(y, s):
    pos, neg = s[y == 1], s[y == 0]
    return (pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean()

# ROC curve "by hand": sort the customers by decreasing score and accumulate
order = np.argsort(-score)
y_sorted = y[order]
tpr = np.concatenate([[0], np.cumsum(y_sorted) / y.sum()])
fpr = np.concatenate([[0], np.cumsum(1 - y_sorted) / (1 - y).sum()])
auc_trapezoid = np.trapezoid(tpr, fpr)

print("AUC by comparing pairs     :", round(float(auc_pairs(y, score)), 4))
print("AUC as area under the curve:", round(float(auc_trapezoid), 4))
print("AUC from scikit-learn      :", round(float(roc_auc_score(y, score)), 4))
print("AUC of the base model (without the scores):", round(float(roc_auc_score(y, m_base.fittedvalues)), 4))
```
<!--output-->
```text
AUC by comparing pairs     : 0.6975
AUC as area under the curve: 0.6975
AUC from scikit-learn      : 0.6975
AUC of the base model (without the scores): 0.599
```

The three calculations give the **same value**, 0.6975: the area under the ROC curve really is the probability that a customer who bought again has a higher score than one who did not. A model with no ranking power would have an AUC of 0.5; a perfect model, 1. The model without the survey scores only reaches **0.599**: the scores take the AUC from 0.60 to 0.70, a sizable gain. Both values remain modest: predicting individual behavior is hard (and our simulated dataset really does contain a lot of chance).

**Calibration.** A good ranking is not always enough: if we want to use $\hat p$ as a **real probability** (for example to compute an expected gain), it must be *calibrated*: among the customers to whom the model gives 70%, about 70% should have bought again. We check this by grouping the customers by tenths of the score.

```python hide
dec = pd.qcut(score, 10, labels=False)
calib = pd.DataFrame({"predicted p": score, "observed": y, "tenth": dec}).groupby("tenth").agg(
    p_predicted=("predicted p", "mean"), observed=("observed", "mean"), n=("observed", "size"))
print(calib.round(3).to_string())

fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2))
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
ax = axes[0]
order_b = np.argsort(-m_base.fittedvalues.to_numpy())
yb = y[order_b]
tpr_b = np.concatenate([[0], np.cumsum(yb) / y.sum()]); fpr_b = np.concatenate([[0], np.cumsum(1 - yb) / (1 - y).sum()])
ax.plot(fpr, tpr, color=BLUE, lw=2); ax.plot(fpr_b, tpr_b, color=ORANGE, lw=2); ax.plot([0, 1], [0, 1], color="#898781", ls=":")
ax.text(0.45, 0.30, f"with the scores: AUC = {roc_auc_score(y, score):.2f}", color=BLUE, fontsize=9)
ax.text(0.45, 0.22, f"without the scores: AUC = {roc_auc_score(y, m_base.fittedvalues):.2f}", color=ORANGE, fontsize=9)
ax.text(0.45, 0.14, "chance: AUC = 0.50", color="#898781", fontsize=9)
ax.set_xlabel("false positive rate (1 - specificity)"); ax.set_ylabel("true positive rate (sensitivity)"); ax.set_title("ROC curve")
ax = axes[1]
ax.plot([0, 1], [0, 1], color="#898781", ls=":")
ax.plot(calib["p_predicted"], calib["observed"], "o-", color=AQUA, lw=1.8)
ax.set_xlabel("predicted probability (mean per tenth)"); ax.set_ylabel("observed repurchase frequency"); ax.set_title("Calibration")
plt.tight_layout()
plt.savefig("figures/ch02-roc-calibration.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
       p_predicted  observed    n
tenth                            
0            0.212     0.287  122
1            0.308     0.207  121
2            0.377     0.397  121
3            0.433     0.421  121
4            0.485     0.537  121
5            0.537     0.479  121
6            0.582     0.595  121
7            0.635     0.628  121
8            0.698     0.661  121
9            0.783     0.836  122
figure saved
```

![Left: ROC curves of the repurchase model with and without the survey scores. Right: calibration curve; the dotted diagonal represents a perfectly calibrated model.](figures/ch02-roc-calibration.png)

On the left, the blue curve (with the scores) is everywhere above the orange curve (without the scores): at the same rate of false alarms, it spots more repurchases. On the right, the points broadly follow the diagonal: the model is **fairly well calibrated**. A few gaps are visible (second tenth: 30.8% predicted, 20.7% observed), but with about 121 customers per tenth, the standard error of an observed proportion is at most $\sqrt{0.25/121}\approx4.5$ points: a gap of 10 points (about two standard errors) in ten classes is nothing to worry about. We will see a formal test in 2.4.4 (Hosmer-Lemeshow).

> ⚠️ **Evaluating on the data used for fitting is optimistic.** The model has seen the answers we ask it to "predict". For an honest estimate, we split the data: we fit on one part (training) and evaluate on the other (test). This is the central subject of Volume III; here is a foretaste (workbook, application 2.3).

```python hide
rng = np.random.default_rng(5)
idx = rng.permutation(len(respondents))
n_train = int(0.7 * len(respondents))
train, test = respondents.iloc[idx[:n_train]], respondents.iloc[idx[n_train:]]
m_train = smf.glm("repurchase_12m ~ welcome_offer + age + channel + product_score + service_score", train, family=sm.families.Binomial()).fit()
print("training AUC:", round(float(roc_auc_score(train["repurchase_12m"], m_train.fittedvalues)), 4), "(", len(train), "customers )")
print("test AUC    :", round(float(roc_auc_score(test["repurchase_12m"], m_train.predict(test))), 4), "(", len(test), "customers )")
```
<!--output-->
```text
training AUC: 0.6841 ( 848 customers )
test AUC    : 0.7193 ( 364 customers )
```

The test AUC (0.719) is *higher* than the training AUC (0.684): this is not an anomaly. With 364 test customers (about 180 per class), the uncertainty on an AUC is of the order of $\sqrt{0.7\times0.3/180}\approx0.03$: a single random split does not let us conclude either that there is overfitting or that there is none. On average, the test AUC tends to be a little lower than the training AUC, and for a reliable estimate we **repeat** the split (cross-validation, Volume III). Remember the principle: **never evaluate a model on the data that fitted it**.

### 2.2.9 Pitfalls of logistic regression

**Perfect separation.** If some combination of the variables separates the 0s from the 1s **perfectly**, the likelihood has no maximum: it keeps increasing as the coefficients grow. A tiny example: six customers, three who did not buy again, with 1, 2 and 3 previous purchases, and three who did, with 4, 5 and 6.

```python hide
import warnings
x_sep = np.array([1.0, 2, 3, 4, 5, 6])
y_sep = np.array([0, 0, 0, 1, 1, 1])
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    try:
        res = sm.GLM(y_sep, sm.add_constant(x_sep), family=sm.families.Binomial()).fit()
        print("estimated slope:", round(float(res.params[1]), 1), "| standard error of the slope:", round(float(res.bse[1]), 1))
        print("predicted probabilities (rounded):", res.fittedvalues.round(3).tolist())
    except Exception as e:
        print(type(e).__name__, ":", e)
    for message in sorted({str(a.message) for a in caught}):
        print("WARNING:", message)
```
<!--output-->
```text
estimated slope: 41.2 | standard error of the slope: 25719.8
predicted probabilities (rounded): [0.0, 0.0, 0.0, 1.0, 1.0, 1.0]
WARNING: Perfect separation or prediction detected, parameter may not be identified
```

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
