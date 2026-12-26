# Chapter 2: Generalized Linear Models — exercises and applications

> 🧭 This workbook chapter goes with chapter 2 of the book. The **applications** go through, step by step, the calculations that the book only summarizes (the IRLS algorithm written by hand, the numerical checks, the model evaluations); the **exercises** are solved at the end. The data are those of the book: `data/customers.csv` (2,000 customers), `data/satisfaction_survey.csv` (scores from 1 to 5) and `data/ch02-sessions.csv` (1,500 browsing sessions, simulated). All the cells of this chapter run **in order** and share their variables.

## Setup

A single cell loads the libraries and the three files; the applications that follow use them.


```python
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
survey = pd.read_csv("data/satisfaction_survey.csv")
survey["product_score"] = survey[["q1", "q2", "q3", "q4"]].mean(axis=1)
survey["service_score"] = survey[["q5", "q6", "q7", "q8"]].mean(axis=1)
respondents = customers.merge(survey[["customer_id", "product_score", "service_score"]], on="customer_id")
sessions = pd.read_csv("data/ch02-sessions.csv")
print(len(customers), "customers,", len(respondents), "survey respondents,", len(sessions), "sessions")
```
<!--output-->
```text
2000 customers, 1212 survey respondents, 1500 sessions
```

## Applications

### Application 2.1 — The IRLS algorithm written by hand

*Sections 2.1.5 and 2.2.5 of the book.* **Goal**: program iteratively reweighted least squares, check that they give the known solution on a tiny example, then that they reproduce `statsmodels` on the repurchase model.

**Step 0: the four rows of the table in 2.1.3.** For each distribution, $b'(\theta)$ and $\phi\,b''(\theta)$ (numerical derivatives of $b$) must match the mean and the variance of a large simulated sample.

```python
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

**Step 1: four customers, one parameter.** Four customers, three of whom bought again: $y=(1,0,1,1)$, logistic model with no variable. The exact solution is $\hat\beta=\log3\approx1.0986$. At each iteration, compute $\mu$, the weight $W=\mu(1-\mu)$, the working response $z=\eta+(y-\mu)/W$, then the weighted mean of $z$.

```python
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

The first two values must be those of the book's calculation by hand (1.000 then 1.0963). Watch the number of correct decimals grow at each step.

**Step 2: the algorithm in general.** A family is described by its link, its inverse link, the derivative $d\mu/d\eta$ and its variance function. The first cell defines the families, the second the `irls` function.

```python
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
```
```python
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
```

**Step 3: two tests.** (1) The four customers: IRLS must find $\log 3$ again. (2) Poisson with no variable on the 2,000 customers: the solution must be $\log\bar y$.

```python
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

**Step 4: comparison with `statsmodels` on the repurchase model.** Build the matrix $X$ with `patsy`, as `statsmodels` does, then compare coefficients and standard errors.

```python
from patsy import dmatrices

formula = "repurchase_12m ~ welcome_offer + age + channel"
model = smf.glm(formula, customers, family=sm.families.Binomial()).fit()
Y, X = dmatrices(formula, customers, return_type="dataframe")
r = irls(X.to_numpy(), Y.to_numpy().ravel(), "binomial")
comparison = pd.DataFrame({
    "coef (our IRLS)": r["beta"], "coef (statsmodels)": model.params.to_numpy(),
    "se (our IRLS)": np.sqrt(np.diag(r["cov"])), "se (statsmodels)": model.bse.to_numpy(),
}, index=X.columns)
print(comparison.round(6).to_string())
print("iterations:", r["iterations"], "| largest gap on the coefficients:", f"{np.max(np.abs(r['beta'] - model.params.to_numpy())):.2e}")
```
<!--output-->
```text
                    coef (our IRLS)  coef (statsmodels)  se (our IRLS)  se (statsmodels)
Intercept                  0.588499            0.588499       0.185372          0.185372
channel[T.Social]         -0.462955           -0.462955       0.115509          0.115509
channel[T.Website]        -0.167719           -0.167719       0.119619          0.119619
welcome_offer              0.493258            0.493258       0.090953          0.090953
age                       -0.015498           -0.015498       0.004351          0.004351
iterations: 5 | largest gap on the coefficients: 3.13e-14
```

**Step 5: a property of the canonical link.** For logistic regression, $\sum_i(y_i-\hat p_i)\,x_{ij}=0$ for each column $x_j$, intercept included. Check it, then explain why the sum of the predicted probabilities equals the number of "yes" answers.

```python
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

### Application 2.2 — The welcome offer: from the crosstab to marginal effects

*Sections 2.2.1 to 2.2.7 of the book.* **Goal**: redo the repurchase study step by step: odds, odds ratio, full model, predicted probabilities, marginal effects, then the survey scores.

**Step 1: probability, odds, logit, and the effect of a coefficient on the probability.** Compute the table (probability, odds, logit) for a few values, then show that the same effect of $+0.5$ on the logit does not give the same gain in percentage points depending on the starting point.

```python
p = np.array([0.05, 0.10, 0.25, 0.50, 0.60, 0.75, 0.90, 0.95])
print(pd.DataFrame({"probability p": p, "odds p/(1-p)": p / (1 - p), "logit": np.log(p / (1 - p))}).round(3).to_string(index=False))
```
<!--output-->
```text
 probability p  odds p/(1-p)  logit
          0.05         0.053 -2.944
          0.10         0.111 -2.197
          0.25         0.333 -1.099
          0.50         1.000  0.000
          0.60         1.500  0.405
          0.75         3.000  1.099
          0.90         9.000  2.197
          0.95        19.000  2.944
```
```python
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

**Step 2: a single binary predictor.** Before fitting anything, everything can be computed by hand from the crosstab. Check that the coefficient of the offer is exactly the logarithm of the odds ratio (saturated model).

```python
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

**Step 3: the full model and its odds ratios.**

```python
model = smf.glm("repurchase_12m ~ welcome_offer + age + channel", customers, family=sm.families.Binomial()).fit()
print(model.summary().tables[1])
print()
print("log-likelihood:", round(model.llf, 2), "| deviance:", round(model.deviance, 2), "| AIC:", round(model.aic, 2), "| n =", int(model.nobs))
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

log-likelihood: -1355.42 | deviance: 2710.83 | AIC: 2720.83 | n = 2000
```
```python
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

**Step 4: predicted probabilities for a profile, and average marginal effects.** For a 36-year-old customer who came through social media, predict the repurchase probability with and without the offer (then check your calculation with `expit`). Next compute the average marginal effect of the offer and of age, and compare with `get_margeff`.

```python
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
```python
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

**Step 5: adding the survey scores (respondents only).** Compare the base model and the enriched model (AIC, odds ratios). The odds ratio of the offer changes between the two, even though the offer is assigned at random: this is **noncollapsibility**.

```python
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

### Application 2.3 — Evaluating a classification model

*Sections 2.2.8 and 2.2.9 of the book.* **Goal**: confusion matrix, ROC curve, AUC computed in three ways, calibration, out-of-sample evaluation, and a case of perfect separation.

**Step 1: confusion matrix at several thresholds.**

```python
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

**Step 2: the AUC in three ways** (comparison of pairs, area under the ROC curve, scikit-learn): the three values must agree.

```python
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

**Step 3: calibration.** Group the respondents by tenth of the score and compare the predicted probability with the observed frequency. The hidden cell that follows draws the ROC curve and the calibration plot (the book's figure).

```python
dec = pd.qcut(score, 10, labels=False)
calib = pd.DataFrame({"predicted p": score, "observed": y, "tenth": dec}).groupby("tenth").agg(
    p_predicted=("predicted p", "mean"), observed=("observed", "mean"), n=("observed", "size"))
print(calib.round(3).to_string())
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
```
```python hide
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
figure saved
```

**Step 4: evaluating out of sample.** Split 70% / 30%, fit on the first part, evaluate on the second. Repeat with other seeds: does the test AUC vary more than its gap with the training AUC?

```python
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

**Step 5: perfect separation.** Six customers: the first three did not buy again, the last three did. Read the warning and the value of the slope carefully.

```python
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

### Application 2.4 — Counts: Poisson, exposure, overdispersion

*Sections 2.3.1 to 2.3.3 of the book.* **Goal**: model the number of orders, see what happens when exposure is forgotten, measure overdispersion and correct for it.

**Step 1: a Poisson model with one categorical variable, then the full model.** The exponentials of the coefficients are rate ratios.

```python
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

**Step 2: exposure.** We simulate 1,500 customers observed for 3, 6, 9 or 12 months; long-standing customers subscribe to the newsletter more often; the true effect of the newsletter is to multiply the rate by 1.2. Compare the naive model, the model with the offset $\log(\text{months})$ and the model where $\log(\text{months})$ is a free variable.

```python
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

**Step 3: measuring overdispersion**, with the ratio $X^2/\text{df}$ and the Cameron-Trivedi test.

```python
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

**Step 4: three remedies**: quasi-Poisson, robust standard errors, negative binomial. Along the way, check by simulation that the variance of the Poisson-Gamma mixture is indeed $\mu+\alpha\mu^2$.

```python
rng = np.random.default_rng(3)
mu0, alpha0, N = 4.0, 0.6, 400_000
lam = rng.gamma(shape=1 / alpha0, scale=mu0 * alpha0, size=N)       # Gamma with mean mu0 and variance alpha0 * mu0²
draws = rng.poisson(lam)
print(f"simulation: mean = {draws.mean():.3f} | variance = {draws.var():.3f}")
print(f"formula   : mean = {mu0:.3f} | variance = {mu0 + alpha0 * mu0**2:.3f}")
```
<!--output-->
```text
simulation: mean = 4.004 | variance = 13.640
formula   : mean = 4.000 | variance = 13.600
```
```python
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

**Step 5: which distribution describes the whole shape?** Compare the observed frequencies with those predicted by Poisson and by the negative binomial (the hidden cell produces the book's figure).

```python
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
```
```python hide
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
figure saved
```

### Application 2.5 — Amounts: Gamma regression versus regression on the logarithm

*Section 2.3.4 of the book.* **Goal**: fit a Gamma regression with a log link on the buyers, reproduce it with IRLS, then compare its predictions in dollars with those of a regression on $\log y$ (the median, not the mean).

```python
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

**Reproducing it with our IRLS** (Application 2.1): the dispersion $\phi$ is unknown, so estimate it by $X^2/(n-p)$ and multiply the covariance by $\hat\phi$.

```python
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

**Gamma versus OLS on $\log y$**: the ratios of means are close, but the predictions in dollars are not. Try Duan's correction too.

```python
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

### Application 2.6 — Checking a model: deviance, residuals, calibration, influence

*Sections 2.4.1 to 2.4.6 of the book.* **Goal**: compute the deviance by hand, compare nested models, produce randomized quantile residuals, test the calibration, compare models by AIC/BIC and spot influential observations.

**Step 1: unit deviance, by hand.** Four customers with $y=(2,5,3,8)$ orders; compare with `statsmodels`, then do the same on the three models of the chapter.

```python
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
```
```python
y4 = np.array([2.0, 5, 3, 8])
mu4 = np.full(4, y4.mean())
print("deviance by hand     :", round(float(unit_deviance("poisson", y4, mu4).sum()), 4))
print("Pearson X² by hand   :", round(float((((y4 - mu4) ** 2) / mu4).sum()), 4))
m4 = sm.GLM(y4, np.ones((4, 1)), family=sm.families.Poisson()).fit()
print("deviance statsmodels :", round(float(m4.deviance), 4), "| Pearson statsmodels:", round(float(m4.pearson_chi2), 4))
```
<!--output-->
```text
deviance by hand     : 4.5829
Pearson X² by hand   : 4.6667
deviance statsmodels : 4.5829 | Pearson statsmodels: 4.6667
```
```python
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

   model  deviance (by hand)  deviance (statsmodels)  null deviance (by hand)  null deviance (statsmodels)  share of deviance explained
logistic            2710.830                2710.830                 2771.867                     2771.867                        0.022
 Poisson            6292.954                6292.954                 6357.639                     6357.639                        0.010
   Gamma            1389.349                1389.349                 1473.452                     1473.452                        0.057
```

**Step 2: likelihood ratio** between nested models (logistic, then the $F$ test for the Gamma regression).

```python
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
```python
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

**Step 3: Pearson and deviance residuals** of the Poisson model: their standard deviation should be close to 1 if the model were correct.

```python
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

**Step 4: randomized quantile residuals** (Dunn and Smyth) for four models. For the logistic regression, compare with the model with no variable: what do you notice?

```python
rng = np.random.default_rng(44)

def quantile_residuals(u_low, u_high):
    u = rng.uniform(u_low, u_high)
    return stats.norm.ppf(np.clip(u, 1e-12, 1 - 1e-12))

y_b = customers["repurchase_12m"].to_numpy()
p_b = logi.fittedvalues.to_numpy()
rq_logi = quantile_residuals(np.where(y_b == 1, 1 - p_b, 0.0), np.where(y_b == 1, 1.0, 1 - p_b))
```

**Negative binomial and Gamma**: their quantile residuals are computed with the cumulative distribution function specific to each model.

```python
y_c = customers["orders_per_year"].to_numpy()
mu_p = poi.fittedvalues.to_numpy()
rq_poi = quantile_residuals(stats.poisson.cdf(y_c - 1, mu_p), stats.poisson.cdf(y_c, mu_p))

nbm = smf.negativebinomial("orders_per_year ~ age + channel + welcome_offer", customers).fit(disp=0)
a_nb, mu_nb = float(nbm.params["alpha"]), np.asarray(nbm.predict())
n_nb, p_nb = 1 / a_nb, (1 / a_nb) / ((1 / a_nb) + mu_nb)
rq_nb = quantile_residuals(stats.nbinom.cdf(y_c - 1, n_nb, p_nb), stats.nbinom.cdf(y_c, n_nb, p_nb))
```

**Summary**: the model with no variable is the point of comparison for the logistic regression; summarize the mean, the standard deviation, the share of $|r|>2$ and the Kolmogorov-Smirnov test.

```python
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
```
<!--output-->
```text
                    model   mean  std dev  share of |r| > 2  p (Kolmogorov-Smirnov)
                 logistic  0.010    1.009             0.048                   0.896
logistic with no variable -0.020    1.008             0.040                   0.257
                  Poisson -0.148    1.675             0.228                   0.000
        negative binomial  0.004    0.991             0.045                   0.849
                    Gamma  0.087    0.833             0.023                   0.000
```
```python hide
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
figure saved
```

**Step 5: dispersion and calibration.** The ratio $X^2/\text{df}$ for the negative binomial, then the Hosmer-Lemeshow test (on the repurchase model, then on browsing sessions where the effect of the duration is hump-shaped).

```python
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
```python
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

**Step 6: binned residuals.** In each duration bin, compare the observed frequency with the probabilities of the linear model and of the quadratic model. (The hidden cell produces the figure.)

```python
bins = pd.cut(sessions["duration_min"], bins=[0, 3, 5, 7, 9, 11, 13, 15, 18, 22, 40])
g = sessions.assign(p_lin=linear.fittedvalues, p_hump=hump.fittedvalues, bin=bins).groupby("bin", observed=True).agg(
    duration=("duration_min", "mean"), observed=("purchase", "mean"), p_linear=("p_lin", "mean"), p_hump=("p_hump", "mean"), n=("purchase", "size"))
print(g.round(3).to_string())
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
```
```python hide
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
figure saved
```

**Step 7: AIC and BIC, influential observations.** Five repurchase models, from "no variable" to "with interactions": do the two criteria choose the same one? Then the leverage and Cook's distance of the logistic model.

```python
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
```python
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

### Application 2.7 — A GAM for the duration of the sessions

*Section 2.5 of the book.* **Goal**: understand a function basis (the "hat" basis by hand), compare splines with 3, 6 and 15 functions, penalize the curvature, then pass the calibration test.

**Step 1: a "hat" basis, by hand.** Four knots, four coefficients: compute $f(5)$, $f(10)$, $f(14)$, $f(25)$.

```python
knots = np.array([0.0, 10.0, 20.0, 30.0])
def hat(x, k):
    return np.maximum(0.0, 1 - np.abs(x - knots[k]) / 10)

gamma = np.array([-1.8, 1.0, -1.2, -2.8])
for x in (5.0, 10.0, 14.0, 25.0):
    weights = [round(float(hat(x, k)), 2) for k in range(4)]
    f = sum(gamma[k] * hat(x, k) for k in range(4))
    print(f"x = {x:4.1f}: weights of the 4 basis functions = {weights} -> f(x) = {f:.3f}")
```
<!--output-->
```text
x =  5.0: weights of the 4 basis functions = [0.5, 0.5, 0.0, 0.0] -> f(x) = -0.400
x = 10.0: weights of the 4 basis functions = [0.0, 1.0, 0.0, 0.0] -> f(x) = 1.000
x = 14.0: weights of the 4 basis functions = [0.0, 0.6, 0.4, 0.0] -> f(x) = 0.120
x = 25.0: weights of the 4 basis functions = [0.0, 0.0, 0.5, 0.5] -> f(x) = -2.000
```

**Step 2: unpenalized splines** of increasing flexibility, compared with the truth (known, because the sessions are simulated).

```python
sessions = pd.read_csv("data/ch02-sessions.csv")
def true_p(d):
    return expit(-1.8 + 3 * np.exp(-((d - 10) / 5) ** 2) - 0.04 * d)

grid = np.linspace(1, 35, 200)
p_true_obs = true_p(sessions["duration_min"].to_numpy())             # true probability of each session
rmse = lambda p_hat: float(np.sqrt(np.mean((p_hat - p_true_obs) ** 2)))

models = {
    "linear": "purchase ~ duration_min",
    "quadratic": "purchase ~ duration_min + I(duration_min**2)",
    "spline, 3 basis functions": "purchase ~ bs(duration_min, df=3, lower_bound=0, upper_bound=40)",
    "spline, 6 basis functions": "purchase ~ bs(duration_min, df=6, lower_bound=0, upper_bound=40)",
    "spline, 15 basis functions": "purchase ~ bs(duration_min, df=15, lower_bound=0, upper_bound=40)",
}
curves, rows = {}, []
for name, f in models.items():
    r = smf.glm(f, sessions, family=sm.families.Binomial()).fit()
    curves[name] = r.predict(pd.DataFrame({"duration_min": grid})).to_numpy()
    rows.append({"model": name, "parameters": len(r.params), "AIC": r.aic, "root mean squared error vs truth": rmse(r.fittedvalues.to_numpy())})
print(pd.DataFrame(rows).round(4).to_string(index=False))
```
<!--output-->
```text
                     model  parameters       AIC  root mean squared error vs truth
                    linear           2 1960.2911                            0.1962
                 quadratic           3 1787.7267                            0.0776
 spline, 3 basis functions           4 1739.8372                            0.0630
 spline, 6 basis functions           7 1703.4622                            0.0306
spline, 15 basis functions          16 1708.0771                            0.0491
```

**Step 3: penalizing the curvature.** Take 12 basis functions and sweep the smoothing parameter $\lambda$ (`alpha`), keeping the lowest AIC. Watch how the effective degrees of freedom shrink as $\lambda$ increases.

```python
from statsmodels.gam.api import GLMGam, BSplines

basis = BSplines(sessions[["duration_min"]], df=[12], degree=[3])      # 12 basis functions: generous, the penalty will sort them out
y_s = sessions["purchase"].to_numpy()
X0 = np.ones((len(sessions), 1))                                       # intercept only: everything else is in the smooth term

rows, fits = [], {}
for alpha in [0.01, 0.1, 1, 10, 30, 100, 1000, 10000]:
    res = GLMGam(y_s, exog=X0, smoother=basis, alpha=alpha, family=sm.families.Binomial()).fit()
    fits[alpha] = res
    rows.append({"alpha (lambda)": alpha, "edf of the smooth": res.edf.sum() - 1, "AIC": res.aic,
                 "root mean squared error vs truth": rmse(res.fittedvalues)})
tab_alpha = pd.DataFrame(rows)
print(tab_alpha.round(4).to_string(index=False))
alpha_opt = float(tab_alpha.loc[tab_alpha["AIC"].idxmin(), "alpha (lambda)"])
gam = fits[alpha_opt]
print("\nalpha selected (lowest AIC):", alpha_opt, "| edf of the smooth =", round(float(gam.edf.sum() - 1), 2))
```
<!--output-->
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

**Step 4: does the GAM pass the Hosmer-Lemeshow test?** (The `hosmer_lemeshow` function is defined in Application 2.6.) The hidden cell produces the book's figure.

```python
for name, p in [("linear", smf.glm("purchase ~ duration_min", sessions, family=sm.families.Binomial()).fit().fittedvalues.to_numpy()),
                ("quadratic", smf.glm("purchase ~ duration_min + I(duration_min**2)", sessions, family=sm.families.Binomial()).fit().fittedvalues.to_numpy()),
                ("penalized GAM", gam.fittedvalues)]:
    hl, df, p_val, _ = hosmer_lemeshow(y_s, p)
    print(f"{name:14s}: HL = {hl:7.2f} on {df} df, p = {p_val:.4f}")
```
<!--output-->
```text
linear        : HL =  243.18 on 8 df, p = 0.0000
quadratic     : HL =   54.33 on 8 df, p = 0.0000
penalized GAM : HL =    6.29 on 8 df, p = 0.6146
```
```python hide
grid = np.linspace(1, 35, 200)
def true_p(d):
    return expit(-1.8 + 3 * np.exp(-((d - 10) / 5) ** 2) - 0.04 * d)
p_gam = gam.predict(exog=np.ones((len(grid), 1)), exog_smooth=grid[:, None])
bins = pd.cut(sessions["duration_min"], bins=[0, 3, 5, 7, 9, 11, 13, 15, 18, 22, 36])
pts = sessions.groupby(bins, observed=True).agg(x=("duration_min", "mean"), y=("purchase", "mean"))

fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
BLUE, ORANGE, AQUA, VIOLET, GRAY = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#52514e"
ax = axes[0]
ax.scatter(pts["x"], pts["y"], color=GRAY, s=24, zorder=3)
ax.plot(grid, true_p(grid), color=GRAY, ls=":", lw=1.3)
for name, c in [("spline, 3 basis functions", ORANGE), ("spline, 6 basis functions", BLUE), ("spline, 15 basis functions", VIOLET)]:
    ax.plot(grid, curves[name], color=c, lw=1.8)
ax.text(24, 0.62, "3 functions: too rigid", color=ORANGE, fontsize=9)
ax.text(24, 0.55, "6 functions", color=BLUE, fontsize=9)
ax.text(24, 0.48, "15 functions: more jittery", color=VIOLET, fontsize=9)
ax.set_xlabel("session duration (minutes)"); ax.set_ylabel("purchase probability"); ax.set_title("Splines without a penalty")
ax = axes[1]
ax.scatter(pts["x"], pts["y"], color=GRAY, s=24, zorder=3, label="observed frequency (per bin)")
ax.plot(grid, true_p(grid), color=GRAY, ls=":", lw=1.3, label="truth (known because simulated)")
ax.plot(grid, p_gam, color=AQUA, lw=2, label=f"penalized GAM (edf = {gam.edf.sum() - 1:.1f})")
ax.set_xlabel("session duration (minutes)"); ax.set_title("Penalized spline (GAM)")
ax.legend(frameon=False, fontsize=8, loc="upper right")
plt.tight_layout()
plt.savefig("figures/ch02-gam-sessions.png", dpi=200, bbox_inches="tight")
print("figure saved")
print("sessions longer than 30 minutes:", int((sessions["duration_min"] > 30).sum()), "out of", len(sessions), "| shorter than 3 minutes:", int((sessions["duration_min"] < 3).sum()))
print("probability predicted by the GAM at 35 min:", round(float(p_gam[-1]), 3), "| true:", round(float(true_p(35.0)), 3))
```
<!--output-->
```text
figure saved
sessions longer than 30 minutes: 10 out of 1500 | shorter than 3 minutes: 33
probability predicted by the GAM at 35 min: 0.135 | true: 0.039
```

**Step 5: with R and `mgcv`.** The reference package chooses $\lambda$ by REML and gives confidence intervals.

```r
suppressPackageStartupMessages(library(mgcv))
sessions <- read.csv("data/ch02-sessions.csv")
m <- gam(purchase ~ s(duration_min), family = binomial, data = sessions, method = "REML")
print(summary(m))
```
<!--output-->
```text

Family: binomial 
Link function: logit 

Formula:
purchase ~ s(duration_min)

Parametric coefficients:
            Estimate Std. Error z value Pr(>|z|)    
(Intercept)  -0.4779     0.0696  -6.867 6.58e-12 ***
---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

Approximate significance of smooth terms:
                edf Ref.df Chi.sq p-value    
s(duration_min) 6.5  7.429  243.6  <2e-16 ***
---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

R-sq.(adj) =  0.211   Deviance explained = 17.5%
-REML = 858.59  Scale est. = 1         n = 1500
```
```r hide
grid <- data.frame(duration_min = seq(1, 35, length.out = 200))
p <- predict(m, grid, type = "link", se.fit = TRUE)
truth <- plogis(-1.8 + 3 * exp(-((grid$duration_min - 10) / 5)^2) - 0.04 * grid$duration_min)
bin <- cut(sessions$duration_min, breaks = c(0, 3, 5, 7, 9, 11, 13, 15, 18, 22, 36))
pts <- aggregate(cbind(duration_min, purchase) ~ bin, data = sessions, FUN = mean)

png("figures/ch02-gam-mgcv.png", width = 1300, height = 800, res = 200)
par(mar = c(4.2, 4.2, 2.2, 0.8))
plot(grid$duration_min, plogis(p$fit), type = "n", ylim = c(0, 0.85), xlab = "session duration (minutes)",
     ylab = "purchase probability", main = "GAM (mgcv, REML) with 95% confidence interval")
polygon(c(grid$duration_min, rev(grid$duration_min)), c(plogis(p$fit - 1.96 * p$se.fit), rev(plogis(p$fit + 1.96 * p$se.fit))),
        col = "#cde2fb", border = NA)
lines(grid$duration_min, plogis(p$fit), col = "#2a78d6", lwd = 2)
lines(grid$duration_min, truth, col = "#52514e", lty = 3, lwd = 1.5)
points(pts$duration_min, pts$purchase, pch = 16, col = "#52514e")
invisible(legend("topright", legend = c("fitted GAM", "95% interval", "truth (simulated)", "observed frequencies"),
                 lty = c(1, NA, 3, NA), pch = c(NA, 15, NA, 16), col = c("#2a78d6", "#cde2fb", "#52514e", "#52514e"), bty = "n", cex = 0.8))
invisible(dev.off())
cat("figure saved\n")
in_band <- truth >= plogis(p$fit - 1.96 * p$se.fit) & truth <= plogis(p$fit + 1.96 * p$se.fit)
cat("share of the grid where the true curve is inside the band:", round(mean(in_band), 3), "\n")
```
<!--output-->
```text
figure saved
share of the grid where the true curve is inside the band: 1 
```

**Step 6: testing whether the effect of age is linear** in the repurchase model: compare the linear model with the `s(age)` model.

```r
library(mgcv)
customers <- read.csv("data/customers.csv")
customers$channel <- factor(customers$acquisition_channel, levels = c("Shop", "Social", "Website"))
linear <- gam(repurchase_12m ~ welcome_offer + channel + age, family = binomial, data = customers, method = "REML")
smooth <- gam(repurchase_12m ~ welcome_offer + channel + s(age), family = binomial, data = customers, method = "REML")
print(round(summary(smooth)$s.table, 3))
print(anova(linear, smooth, test = "Chisq"))
print(AIC(linear, smooth))
```
<!--output-->
```text
         edf Ref.df Chi.sq p-value
s(age) 1.579  1.971  13.87   0.001
Analysis of Deviance Table

Model 1: repurchase_12m ~ welcome_offer + channel + age
Model 2: repurchase_12m ~ welcome_offer + channel + s(age)
  Resid. Df Resid. Dev    Df Deviance Pr(>Chi)
1    1995.0     2710.8                        
2    1993.6     2709.4 1.364   1.4133   0.3311
             df     AIC
linear 5.000000 2720.83
smooth 5.971442 2721.36
```

### Application 2.8 — Excess zeros, Tweedie and the two-part model

*Section 2.6 of the book.* **Goal**: simulate a ZIP, see that our counts have no excess zeros but do have overdispersion, look at a case where the inflation is real, estimate the Tweedie power and compare Tweedie with the two-part model.

**Step 1: a simulated ZIP.** Compare the probability of zero, the mean and the variance with the theory.

```python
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

**Step 2: do our counts have too many zeros?** Poisson, ZIP, negative binomial, ZINB.

```python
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

**Step 3: a case where the inflation is real**: 25% of dormant accounts.

```python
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

**Step 4: the Tweedie distribution.** Check by simulation the probability of zero, the mean and the variance for two values of $\mu$.

```python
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

**Step 5: estimating the power $p$ with R (`mgcv`).**

```r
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

**Step 6: Tweedie versus the two-part model** (logistic $\times$ Gamma): means by channel, calibration by tenth, predicted share of zeros.

```python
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
```

**Calibration**: finally, by tenth of predicted spend, compare the two models with the observed spend, along with the predicted share of zeros.

```python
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

### Application 2.9 — The truth revealed

*Section of the book: chapter summary.* **Goal**: for the three models of the chapter (repurchase, orders, spend), compare the estimates with the truth programmed in `build/shop_data2.py`, in standard errors, then explain the apparent gap in the number of orders by channel.

```python
customers = pd.read_csv("data/customers.csv")
customers["channel"] = pd.Categorical(customers["acquisition_channel"], categories=["Shop", "Social", "Website"])

# (1) repurchase: logistic (truth on the logit scale, channel relative to the shop)
logi = smf.glm("repurchase_12m ~ welcome_offer + age + channel", customers, family=sm.families.Binomial()).fit()
# (2) number of orders: negative binomial (log of the mean)
nbm = smf.negativebinomial("orders_per_year ~ welcome_offer + age + channel", customers).fit(disp=0)
# (3) mean spend of all customers: Tweedie p = 1.45 (log of the mean)
twd = smf.glm("annual_spend ~ welcome_offer + age + channel", customers, family=sm.families.Tweedie(var_power=1.45, link=sm.families.links.Log())).fit(scale="X2")
```

**The gaps to the truth**, estimate by estimate, for the three models:

```python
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
```

**One more check**: do the mean numbers of orders by channel agree with the programmed truth?

```python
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

channel  customers  expected orders  observed orders  gap (in std errors of the mean)
   Shop        504            3.818            4.137                            1.930
 Social        816            3.620            3.464                           -1.293
Website        680            4.219            4.197                           -0.154

expected heterogeneity: (1 + 0.5) × (1 + relative variance of exp(0.22 F1 + 0.10 F2)) - 1 = 0.611
```

## Exercises

> 🧭 Try by hand first (or on paper), then check with code, and only then read the solution. ⭐ = direct application, ⭐⭐ = requires some reasoning, ⭐⭐⭐ = synthesis or proof.

### Exercise 2.1 ⭐ — Odds and logit (sections 2.2.1 and 2.2.2)

(a) A customer has a repurchase probability of $0.8$: what are the odds, and what is the logit? (b) A logistic model gives $\operatorname{logit}(p)=-0.4+0.9\,x$, where $x$ is the number of orders placed last year. Compute $p$ for $x=0,1,2$. (c) What is the odds ratio associated with one more order? By how many percentage points does the probability increase from $x=0$ to $x=1$, then from $x=1$ to $x=2$? Why are the two gains not equal?

### Exercise 2.2 ⭐ — Odds ratio, relative risk (section 2.2.3)

Out of 200 customers who subscribe to the newsletter, 60 made a purchase; out of 300 who do not, 45 did. Compute by hand the risk difference, the relative risk and the odds ratio, then a 95% confidence interval for the odds ratio (standard error of the log-OR: $\sqrt{1/a+1/b+1/c+1/d}$). Check with a logistic regression.

### Exercise 2.3 ⭐ — Poisson regression (section 2.3.1)

A Poisson model for the number of orders per year gives $\log\mu=1.2-0.01\times\text{age}+0.2\times\text{website}$ (the "website" variable is 1 for a customer acquired through the website, 0 for the shop). (a) Give the mean number of orders of a 40-year-old customer acquired through the website, and of a 40-year-old customer acquired in the shop. (b) By what factor is the mean number multiplied for 10 more years of age? (c) What is the probability that a 40-year-old customer acquired through the website places **no** order at all, if the Poisson distribution is correct?

### Exercise 2.4 ⭐⭐ — IRLS by hand (section 2.1.5)

Three customers: $x=(0,1,2)$ and $y=(1,3,5)$ orders. We fit a Poisson model, $\log\mu=\beta_0+\beta_1x$. (a) Starting from $\beta^{(0)}=(0,0)$, compute by hand **one iteration** of IRLS (weights, working response, weighted regression). (b) Write the full code of the algorithm up to convergence and compare with `statsmodels`.

### Exercise 2.5 ⭐⭐ — Deviance and likelihood ratio (sections 2.4.1 and 2.4.2)

With the data of Exercise 2.4: (a) compute by hand the deviance of the model **with no variable** ($\hat\mu=\bar y$) and the Pearson statistic. (b) What is the deviance of the model with $x$? Use the likelihood ratio to test whether $x$ is useful (1 degree of freedom).

### Exercise 2.6 ⭐⭐ — Offset (section 2.3.2)

Three carriers delivered parcels and recorded some late deliveries: A delivered 200 thousand parcels with 30 late deliveries; B, 50 thousand with 12 late; C, 400 thousand with 40 late. (a) Compute the late delivery rates per thousand parcels and the rate ratios B/A and C/A. (b) Fit a Poisson regression with and without an offset: what would you conclude in each case?

### Exercise 2.7 ⭐⭐ — Overdispersion (section 2.3.3)

A Poisson regression on $n=305$ customers with 5 parameters gives a Pearson statistic $X^2=540$. The coefficient of the "Social" variable is $0.30$ with a standard error of $0.12$. (a) Estimate the dispersion $\hat\phi$. (b) Correct the standard error and the $z$ statistic. Does the conclusion change at the 5% level?

### Exercise 2.8 ⭐⭐ — Regression on $\log y$ (section 2.3.4)

The logarithm of spend is regressed on explanatory variables; for a given customer, the model predicts $\log\hat y=5.0$, and the residual standard deviation is $\hat\sigma=0.9$. (a) What is $e^{5.0}$? Is it the predicted mean spend? (b) If the residuals are normal, what is the predicted mean spend? Check by simulation.

### Exercise 2.9 ⭐⭐ — Comparing models (section 2.4.5)

The deviances of three repurchase models are $D_{\text{full}}=2{,}710.83$ (offer, age, channel: 5 parameters), $D_{\text{no offer}}=2{,}740.47$ (4 parameters) and $D_{\text{no channel}}=2{,}728.57$ (3 parameters), for $n=2{,}000$. (a) Use the likelihood ratio to test whether the offer is useful, then the channel. (b) Compute the difference in AIC and in BIC in each case. Do the criteria agree with the tests?

### Exercise 2.10 ⭐⭐⭐ — On the data: the city (section 2.4.2)

The file `customers.csv` contains the city of each customer. Does the city improve the repurchase model `offer + age + channel`? Use the likelihood ratio test, the AIC and the BIC, and interpret.

### Exercise 2.11 ⭐⭐ — Choosing a threshold (section 2.2.8)

With the repurchase model enriched with the survey scores (section 2.2.7), find the threshold that maximizes the **Youden index** $J=\text{sensitivity}+\text{specificity}-1$, and compare it with the threshold of 0.5.

### Exercise 2.12 ⭐⭐ — GAM: choosing the flexibility (section 2.5.2)

On the browsing sessions (`ch02-sessions.csv`), fit logistic regressions on B-splines with 4 to 12 basis functions and choose the number that minimizes the AIC. What advantage does penalization have over this search?

### Exercise 2.13 ⭐⭐ — Excess zeros (section 2.6.1)

In a ZIP model whose Poisson part has mean $\mu=4$, which inflation probability $\pi$ gives a variance/mean ratio equal to 2? What is then the probability of observing a zero? Check by simulation.

### Exercise 2.14 ⭐⭐⭐ — A proof, and Tweedie (sections 2.1.3 and 2.6.3)

(a) Show that the Gamma distribution with mean $\mu$ and shape $\nu$ belongs to the exponential family, with $\theta=-1/\mu$, $b(\theta)=-\log(-\theta)$ and $\phi=1/\nu$, and recover $\mathrm{Var}(Y)=\mu^2/\nu$ with the proposition of 2.1.3. (b) For a Tweedie distribution with mean $\mu=100$, $\phi=15$, $p=1.3$, compute the probability of zero, then the parameters $(\lambda,\alpha,\theta)$ of the corresponding Poisson-Gamma sum, and check by simulation.

## Solutions

### Solution 2.1

(a) Odds $=0.8/0.2=4$; logit $=\log4\approx1.386$. (b) $p(0)=\operatorname{expit}(-0.4)=0.401$; $p(1)=\operatorname{expit}(0.5)=0.622$; $p(2)=\operatorname{expit}(1.4)=0.802$. (c) The odds ratio is $e^{0.9}=2.46$ for one more order. The probability rises by $22.1$ points and then by $18.0$ points: the effect is **constant on the logit** but not on the probability (it is largest around $p=0.5$ and shrinks as you move away from it: 2.2.2).

```python
print("odds =", 0.8 / 0.2, "| logit =", round(float(np.log(4)), 4))
p_x = expit(-0.4 + 0.9 * np.array([0, 1, 2]))
print("probabilities:", p_x.round(4), "| OR =", round(float(np.exp(0.9)), 4))
print("gains in points:", (100 * np.diff(p_x)).round(2))
```
<!--output-->
```text
odds = 4.0 | logit = 1.3863
probabilities: [0.4013 0.6225 0.8022] | OR = 2.4596
gains in points: [22.11 17.97]
```

### Solution 2.2

$\hat p_1=60/200=0.30$ and $\hat p_0=45/300=0.15$. Risk difference $=0.15$ (15 points); relative risk $=0.30/0.15=2.0$; odds ratio $=\dfrac{0.30/0.70}{0.15/0.85}=\dfrac{0.4286}{0.1765}=2.43$. Standard error of the log-OR: $\sqrt{\frac1{60}+\frac1{140}+\frac1{45}+\frac1{255}}=0.2235$; interval for $\log$ OR: $0.887\pm1.96\times0.2235$, that is $[0.449,\ 1.325]$, so the OR lies in $[1.57,\ 3.76]$. The RR (2.0) is smaller than the OR (2.43): the OR exaggerates the relative risk because the event is not rare (15% to 30%).

```python
a, b, c, d = 60, 140, 45, 255                              # with: purchase / no purchase; without: purchase / no purchase
p1, p0 = a / (a + b), c / (c + d)
or_ = (a * d) / (b * c)
se = np.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
print(f"risk difference = {p1 - p0:.3f} | RR = {p1 / p0:.3f} | OR = {or_:.4f}")
print(f"95% CI of the OR: [{np.exp(np.log(or_) - 1.96 * se):.3f}, {np.exp(np.log(or_) + 1.96 * se):.3f}]  (standard error of the log-OR = {se:.4f})")
tab2 = pd.DataFrame({"newsletter": [1] * 200 + [0] * 300, "purchase": [1] * 60 + [0] * 140 + [1] * 45 + [0] * 255})
m2 = smf.glm("purchase ~ newsletter", tab2, family=sm.families.Binomial()).fit()
print("logistic regression: OR =", round(float(np.exp(m2.params["newsletter"])), 4), "| 95% CI:", np.exp(m2.conf_int().loc["newsletter"]).round(3).tolist())
```
<!--output-->
```text
risk difference = 0.150 | RR = 2.000 | OR = 2.4286
95% CI of the OR: [1.567, 3.764]  (standard error of the log-OR = 0.2235)
logistic regression: OR = 2.4286 | 95% CI: [1.567, 3.764]
```

### Solution 2.3

(a) Website, age 40: $\mu=e^{1.2-0.4+0.2}=e^{1.0}=2.718$ orders; shop: $e^{0.8}=2.226$. (b) For 10 more years: $e^{-0.1}=0.905$, or 9.5% fewer orders. The website is associated with $e^{0.2}=1.221$ times as many orders as the shop. (c) $P(Y=0)=e^{-\mu}=e^{-2.718}=0.066$: 6.6% of zeros expected (under Poisson).

```python
mu_website, mu_shop = np.exp(1.2 - 0.01 * 40 + 0.2), np.exp(1.2 - 0.01 * 40)
print("means (website, shop):", round(float(mu_website), 3), round(float(mu_shop), 3))
print("factor for +10 years:", round(float(np.exp(-0.1)), 4), "| website/shop factor:", round(float(np.exp(0.2)), 4))
print("P(Y = 0 | website, age 40) =", round(float(stats.poisson.pmf(0, mu_website)), 4))
```
<!--output-->
```text
means (website, shop): 2.718 2.226
factor for +10 years: 0.9048 | website/shop factor: 1.2214
P(Y = 0 | website, age 40) = 0.066
```

### Solution 2.4

(a) With $\beta^{(0)}=(0,0)$: $\eta=0$ and $\mu=e^0=1$ for everyone, so $W_i=\mu_i=1$ (for Poisson with a log link, $W=\mu$) and $z_i=\eta_i+(y_i-\mu_i)/\mu_i=(0,2,4)$. The regression of $z$ on $x$ (all weights equal to 1) has slope $\frac{\sum(x-1)(z-2)}{\sum(x-1)^2}=\frac{(-1)(-2)+0+(1)(2)}{2}=2$ and intercept $\bar z-2\bar x=2-2=0$: so $\beta^{(1)}=(0,\ 2)$. (b) The second iteration, with $\mu=(1,\,e^2,\,e^4)$, already gives much more reasonable values; the algorithm converges in a few steps (see the code).

```python
x4 = np.array([0.0, 1, 2]); y4 = np.array([1.0, 3, 5])
X4 = np.column_stack([np.ones(3), x4])
beta = np.zeros(2)
for it in range(1, 9):
    eta = X4 @ beta
    mu = np.exp(eta)
    w = mu                                           # Poisson weights (log link)
    z = eta + (y4 - mu) / mu                          # working response
    beta = np.linalg.solve(X4.T @ (w[:, None] * X4), X4.T @ (w * z))
    if it <= 4:
        print(f"iteration {it}: beta = {beta.round(5)}")
m4 = sm.GLM(y4, X4, family=sm.families.Poisson()).fit()
print("after 8 iterations:", beta.round(6), "| statsmodels:", m4.params.round(6))
```
<!--output-->
```text
iteration 1: beta = [0. 2.]
iteration 2: beta = [-0.17925  1.63377]
iteration 3: beta = [0.00434 1.15568]
iteration 4: beta = [0.1661  0.82978]
after 8 iterations: [0.207929 0.723349] | statsmodels: [0.207929 0.723349]
```

### Solution 2.5

(a) With no variable, $\hat\mu=3$: $D=2\big[1\log\frac13+3\log1+5\log\frac53-(9-9)\big]=2[-1.0986+0+2.5541]=2.911$; Pearson $=\frac{(1-3)^2+0+(5-3)^2}{3}=2.667$. (b) The deviance of the model with $x$, computed below, is much smaller: the difference $D_0-D_1$ is compared with $\chi^2_1$.

```python
mu0 = np.full(3, y4.mean())
d0 = 2 * np.sum(y4 * np.log(y4 / mu0) - (y4 - mu0))
print("deviance with no variable:", round(float(d0), 4), "| Pearson:", round(float(np.sum((y4 - mu0) ** 2 / mu0)), 4))
m0 = sm.GLM(y4, np.ones((3, 1)), family=sm.families.Poisson()).fit()
print("statsmodels: null deviance =", round(float(m0.deviance), 4), "| deviance with x =", round(float(m4.deviance), 4))
delta = m0.deviance - m4.deviance
print(f"likelihood ratio: {delta:.4f} on 1 df, p = {stats.chi2.sf(delta, 1):.4f}")
```
<!--output-->
```text
deviance with no variable: 2.911 | Pearson: 2.6667
statsmodels: null deviance = 2.911 | deviance with x = 0.1363
likelihood ratio: 2.7748 on 1 df, p = 0.0958
```

The deviance of the model with $x$ is 0.136: it follows the three points almost perfectly (the estimated slope is $0.7233$, a factor of $e^{0.7233}=2.06$ per unit of $x$). Yet the difference $2.911-0.136=2.77$ gives $p=0.096$: at the 5% level, we **do not reject** the absence of an effect of $x$. With only 3 observations, the test has very little power (and the $\chi^2$ approximation is doubtful anyway for such a small sample): a huge slope is not "significant", for lack of data.

### Solution 2.6

(a) Rates per thousand parcels: A $=30/200=0.15$; B $=12/50=0.24$; C $=40/400=0.10$. Rate ratios: B/A $=1.6$, C/A $=0.667$: B is the worst carrier, C the best. (b) With the offset $\log(\text{exposure})$, the model (saturated: 3 parameters for 3 carriers) reproduces these ratios exactly. **Without** the offset, it compares raw numbers of late deliveries (30, 12, 40): it concludes that B has $12/30=0.4$ times as many late deliveries as A, and C $1.33$ times as many. The ranking is completely reversed, because C delivers far more parcels.

```python
carriers = pd.DataFrame({"carrier": ["A", "B", "C"], "thousands": [200, 50, 400], "late": [30, 12, 40]})
carriers["rate"] = carriers["late"] / carriers["thousands"]
print(carriers.to_string(index=False))
with_o = smf.glm("late ~ carrier", carriers, family=sm.families.Poisson(), offset=np.log(carriers["thousands"])).fit()
without_o = smf.glm("late ~ carrier", carriers, family=sm.families.Poisson()).fit()
print("rate ratios with the offset (B/A, C/A):", np.exp(with_o.params[["carrier[T.B]", "carrier[T.C]"]]).round(3).tolist())
print("ratios without the offset (B/A, C/A)  :", np.exp(without_o.params[["carrier[T.B]", "carrier[T.C]"]]).round(3).tolist())
```
<!--output-->
```text
carrier  thousands  late  rate
      A        200    30  0.15
      B         50    12  0.24
      C        400    40  0.10
rate ratios with the offset (B/A, C/A): [1.6, 0.667]
ratios without the offset (B/A, C/A)  : [0.4, 1.333]
```

### Solution 2.7

(a) $\hat\phi=X^2/(n-p)=540/(305-5)=1.8$. (b) The corrected standard error is $0.12\times\sqrt{1.8}=0.161$, and $z=0.30/0.161=1.86$ instead of $2.5$. The p-value goes from $0.012$ to $0.062$: the effect is **significant** at the 5% level with the Poisson distribution, but **no longer is** after the correction. This is exactly the danger of uncorrected overdispersion.

```python
phi = 540 / (305 - 5)
se_c = 0.12 * np.sqrt(phi)
z_nc, z_c = 0.30 / 0.12, 0.30 / se_c
print(f"phi = {phi:.2f} | corrected standard error = {se_c:.4f}")
print(f"uncorrected z = {z_nc:.2f} (p = {2 * stats.norm.sf(z_nc):.4f}) | corrected z = {z_c:.2f} (p = {2 * stats.norm.sf(z_c):.4f})")
```
<!--output-->
```text
phi = 1.80 | corrected standard error = 0.1610
uncorrected z = 2.50 (p = 0.0124) | corrected z = 1.86 (p = 0.0624)
```

### Solution 2.8

(a) $e^{5.0}=148.4$ dollars: this is the predicted **median** (if the residuals of $\log y$ are symmetric), not the mean. (b) For $\log Y\sim\mathcal N(5,\,0.9^2)$, $E[Y]=e^{5+\sigma^2/2}=e^{5+0.405}=148.4\times1.499=222.5$ dollars: the mean is **50% larger** than $e^{5}$. Transforming back without a correction means systematically underestimating the mean spend (2.3.4).

```python
rng = np.random.default_rng(8)
y_sim = rng.lognormal(mean=5.0, sigma=0.9, size=1_000_000)
print("exp(5.0) =", round(float(np.exp(5.0)), 1), "| simulated median:", round(float(np.median(y_sim)), 1))
print("exp(5 + sigma²/2) =", round(float(np.exp(5.0 + 0.9 ** 2 / 2)), 1), "| simulated mean:", round(float(y_sim.mean()), 1))
```
<!--output-->
```text
exp(5.0) = 148.4 | simulated median: 148.6
exp(5 + sigma²/2) = 222.5 | simulated mean: 222.6
```

### Solution 2.9

(a) Offer: $\Delta D=2{,}740.47-2{,}710.83=29.64$ on 1 df, $p=5.2\times10^{-8}$; channel: $\Delta D=2{,}728.57-2{,}710.83=17.74$ on 2 df, $p=1.4\times10^{-4}$. Both variables are needed. (b) $\Delta\mathrm{AIC}=\Delta D-2q$ and $\Delta\mathrm{BIC}=\Delta D-q\log n$ (with $\log2000=7.60$): for the offer, $\Delta\mathrm{AIC}=27.64$ and $\Delta\mathrm{BIC}=22.04$; for the channel, $\Delta\mathrm{AIC}=13.74$ and $\Delta\mathrm{BIC}=2.54$. All the gaps are positive: the criteria keep each variable, in agreement with the tests; the BIC is much less enthusiastic about the channel ($+2.5$ only), which is the closest call.

```python
n = 2000
for name, d_red, d_full, q in [("offer", 2740.47, 2710.83, 1), ("channel", 2728.57, 2710.83, 2)]:
    dd = d_red - d_full
    print(f"{name:8s}: ΔD = {dd:6.2f} on {q} df | p = {stats.chi2.sf(dd, q):.2e} | ΔAIC = {dd - 2 * q:6.2f} | ΔBIC = {dd - q * np.log(n):6.2f}")
```
<!--output-->
```text
offer   : ΔD =  29.64 on 1 df | p = 5.20e-08 | ΔAIC =  27.64 | ΔBIC =  22.04
channel : ΔD =  17.74 on 2 df | p = 1.41e-04 | ΔAIC =  13.74 | ΔBIC =   2.54
```

### Solution 2.10

Let us add the city (6 levels, so 5 more parameters) to the repurchase model and test it.

```python
customers = pd.read_csv("data/customers.csv")
customers["channel"] = pd.Categorical(customers["acquisition_channel"], categories=["Shop", "Social", "Website"])
base = smf.glm("repurchase_12m ~ welcome_offer + age + channel", customers, family=sm.families.Binomial()).fit()
with_city = smf.glm("repurchase_12m ~ welcome_offer + age + channel + C(city)", customers, family=sm.families.Binomial()).fit()
dd = base.deviance - with_city.deviance
print(f"ΔD = {dd:.2f} on 5 df | p (likelihood ratio) = {stats.chi2.sf(dd, 5):.3f}")
print(f"AIC: without city = {base.aic:.1f} | with city = {with_city.aic:.1f} | BIC: without = {base.bic_llf:.1f} | with = {with_city.bic_llf:.1f}")
ci = with_city.conf_int()
print(pd.DataFrame({"OR": np.exp(with_city.params), "CI95 low": np.exp(ci[0]), "CI95 high": np.exp(ci[1])}).filter(like="city", axis=0).round(3).to_string())
```
<!--output-->
```text
ΔD = 1.13 on 5 df | p (likelihood ratio) = 0.952
AIC: without city = 2720.8 | with city = 2729.7 | BIC: without = 2748.8 | with = 2785.7
                      OR  CI95 low  CI95 high
C(city)[T.City A]  0.985     0.687      1.411
C(city)[T.City B]  1.002     0.713      1.407
C(city)[T.City C]  0.901     0.648      1.253
C(city)[T.City D]  1.062     0.774      1.457
C(city)[T.City E]  1.023     0.773      1.354
```

The city does not improve the model: $\Delta D=1.13$ for 5 degrees of freedom ($p=0.95$, a perfectly ordinary result if the city has no effect). The AIC **gets worse** (from 2,720.8 to 2,729.7) and the BIC even more so (from 2,748.8 to 2,785.7): the five extra parameters bring almost nothing in likelihood. The odds ratios of all the cities relative to the reference level ("Another city") lie between 0.90 and 1.06, with confidence intervals that all contain 1. **Conclusion: the city has no detectable effect on repurchase**, and we keep the model without it. (In the simulation, the city does indeed play no role: it is drawn at random, independently of everything else.)

### Solution 2.11

Sweep the thresholds from 0.05 to 0.95 and keep the one that maximizes $J$.

```python
survey = pd.read_csv("data/satisfaction_survey.csv")
survey["product_score"] = survey[["q1", "q2", "q3", "q4"]].mean(axis=1)
survey["service_score"] = survey[["q5", "q6", "q7", "q8"]].mean(axis=1)
resp = customers.merge(survey[["customer_id", "product_score", "service_score"]], on="customer_id")
rich = smf.glm("repurchase_12m ~ welcome_offer + age + channel + product_score + service_score", resp, family=sm.families.Binomial()).fit()
yr, sr = resp["repurchase_12m"].to_numpy(), rich.fittedvalues.to_numpy()

thresholds = np.arange(0.05, 0.96, 0.01)
sens = np.array([((sr >= s) & (yr == 1)).sum() / (yr == 1).sum() for s in thresholds])
spec = np.array([((sr < s) & (yr == 0)).sum() / (yr == 0).sum() for s in thresholds])
J = sens + spec - 1
k = int(np.argmax(J))
print(f"best threshold (Youden) = {thresholds[k]:.2f} | sensitivity = {sens[k]:.3f} | specificity = {spec[k]:.3f} | J = {J[k]:.3f}")
k5 = int(np.argmin(np.abs(thresholds - 0.5)))
print(f"threshold 0.50          : sensitivity = {sens[k5]:.3f} | specificity = {spec[k5]:.3f} | J = {J[k5]:.3f}")
print("repurchase rate in the sample:", round(float(yr.mean()), 3))
```
<!--output-->
```text
best threshold (Youden) = 0.57 | sensitivity = 0.526 | specificity = 0.772 | J = 0.298
threshold 0.50          : sensitivity = 0.663 | specificity = 0.620 | J = 0.283
repurchase rate in the sample: 0.505
```

The Youden threshold is **0.57**: sensitivity 0.526, specificity 0.772, $J=0.298$. At the 0.5 threshold, $J=0.283$. The gain is tiny: the curve of $J$ is very flat around its maximum. Keep two ideas in mind. (1) A "best" threshold chosen on the data used to fit the model is a little optimistic (2.2.8). (2) The Youden index gives the same weight to both types of error; in practice, the right threshold depends on their **costs** (here, contacting a customer for nothing costs little, while letting a valuable customer leave costs a lot).

### Solution 2.12

Fit one spline for each `df` and compare the AICs.

```python
sessions = pd.read_csv("data/ch02-sessions.csv")
rows = []
for k in range(4, 13):
    r = smf.glm(f"purchase ~ bs(duration_min, df={k}, lower_bound=0, upper_bound=40)", sessions, family=sm.families.Binomial()).fit()
    rows.append({"basis functions": k, "parameters": len(r.params), "AIC": r.aic})
res = pd.DataFrame(rows)
res["ΔAIC"] = res["AIC"] - res["AIC"].min()
print(res.round(1).to_string(index=False))
print("number of basis functions selected:", int(res.loc[res["AIC"].idxmin(), "basis functions"]))
```
<!--output-->
```text
 basis functions  parameters    AIC  ΔAIC
               4           5 1722.1  18.7
               5           6 1704.2   0.8
               6           7 1703.5   0.0
               7           8 1703.6   0.1
               8           9 1703.9   0.4
               9          10 1705.7   2.2
              10          11 1707.4   4.0
              11          12 1709.1   5.7
              12          13 1707.7   4.2
number of basis functions selected: 6
```

The AIC is lowest for 6 basis functions (1,703.5), but the values for 5, 7 and 8 functions are only 0.8, 0.1 and 0.4 points away: a **plateau**, not a sharp minimum. With 4 functions the curve is too rigid ($+18.7$); from 9 functions on, the AIC climbs back by 2 to 6 points. The advantage of **penalization** is precisely that it avoids this trial and error: you take a generous basis, and the smoothing parameter $\lambda$, chosen automatically, sets the flexibility (we had obtained 6.5 effective degrees of freedom, in the middle of this plateau).

### Solution 2.13

The variance/mean ratio of a ZIP is $1+\pi\mu$. With $\mu=4$: $1+4\pi=2$, so $\pi=0.25$. The probability of a zero is $\pi+(1-\pi)e^{-\mu}=0.25+0.75\,e^{-4}=0.25+0.75\times0.0183=0.2637$.

```python
rng = np.random.default_rng(13)
N = 1_000_000
y_zip = np.where(rng.random(N) < 0.25, 0, rng.poisson(4, N))
print(f"simulated variance / mean = {y_zip.var() / y_zip.mean():.3f} (expected 2) | simulated P(0) = {np.mean(y_zip == 0):.4f} | formula = {0.25 + 0.75 * np.exp(-4):.4f}")
```
<!--output-->
```text
simulated variance / mean = 2.001 (expected 2) | simulated P(0) = 0.2641 | formula = 0.2637
```

### Solution 2.14

(a) The density of the Gamma distribution with mean $\mu$ and shape $\nu$ is

$$f(y)=\frac{1}{\Gamma(\nu)}\Big(\frac\nu\mu\Big)^\nu y^{\nu-1}e^{-\nu y/\mu},$$

so $\log f=\nu\big(-\tfrac y\mu-\log\mu\big)+(\nu-1)\log y+\nu\log\nu-\log\Gamma(\nu)$. With $\theta=-1/\mu$, $\phi=1/\nu$ and $b(\theta)=-\log(-\theta)=\log\mu$, we get $\dfrac{y\theta-b(\theta)}{\phi}=\nu\big(-\tfrac y\mu-\log\mu\big)$: the rest does not depend on $\theta$, it is $c(y,\phi)$. Then $b'(\theta)=-1/\theta=\mu$ and $b''(\theta)=1/\theta^2=\mu^2$, hence $\mathrm{Var}(Y)=\phi\,b''(\theta)=\mu^2/\nu$: the coefficient of variation $1/\sqrt\nu$ is constant. (b) $P(Y=0)=\exp\big(-\mu^{2-p}/(\phi(2-p))\big)$ with $\mu^{0.7}=100^{0.7}=25.12$, so $\lambda=25.12/(15\times0.7)=2.392$ and $P(Y=0)=e^{-2.392}=0.091$. Then $\alpha=\frac{2-p}{p-1}=\frac{0.7}{0.3}=2.333$ and $\theta=\phi(p-1)\mu^{p-1}=15\times0.3\times100^{0.3}=4.5\times3.981=17.91$; as a check, $\lambda\alpha\theta=2.392\times2.333\times17.91\approx100$.

```python
mu_t, phi_t, p_t = 100.0, 15.0, 1.3
lam = mu_t ** (2 - p_t) / (phi_t * (2 - p_t)); alpha = (2 - p_t) / (p_t - 1); theta = phi_t * (p_t - 1) * mu_t ** (p_t - 1)
print(f"lambda = {lam:.3f} | alpha = {alpha:.3f} | theta = {theta:.3f} | lambda*alpha*theta = {lam * alpha * theta:.2f} | P(0) = exp(-lambda) = {np.exp(-lam):.4f}")
rng = np.random.default_rng(14)
N = 500_000
n_orders = rng.poisson(lam, N)
y_t = np.where(n_orders > 0, rng.gamma(np.maximum(n_orders, 1) * alpha, theta), 0.0)
print(f"simulation: P(0) = {np.mean(y_t == 0):.4f} | mean = {y_t.mean():.2f} | variance = {y_t.var():.1f} | phi * mu^p = {phi_t * mu_t ** p_t:.1f}")
```
<!--output-->
```text
lambda = 2.392 | alpha = 2.333 | theta = 17.915 | lambda*alpha*theta = 100.00 | P(0) = exp(-lambda) = 0.0914
simulation: P(0) = 0.0918 | mean = 99.82 | variance = 5962.3 | phi * mu^p = 5971.6
```

The simulation confirms the calculation: $P(Y=0)=0.0918$ simulated against $0.0914$ in theory, mean $99.82$ against 100, variance $5{,}962$ against $\phi\mu^p=5{,}972$. The parameters $(\lambda,\alpha,\theta)=(2.392,\ 2.333,\ 17.91)$ are therefore consistent with the Tweedie distribution as stated.
