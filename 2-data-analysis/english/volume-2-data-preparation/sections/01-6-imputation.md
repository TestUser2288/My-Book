```python hide
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, "build")
import tools_ch01 as C
D = os.environ["DATA"]
```

## 1.6 ➕ Going further: imputation strategies and their impact

> 🧭 **Supplementary section.** It assumes section 1.1 (the missingness mechanisms). Imputation methods are compared here **with the truth**, which is the only honest way to judge them.

To **impute** is to replace a missing value with an estimated one. It is tempting (models like complete tables) and risky (you are manufacturing data). The right question is not "which method is the best?" but: **what do you want to preserve, and what do the other columns let you know?** For once, the chapter's data let us measure what each method damages, since we know the truth.

### 1.6.1 Imputing is predicting: what you want to preserve

An imputation is a **prediction** of the missing value from what is known elsewhere. You can judge it on three criteria, which do not always go together.

| You want to preserve... | Why | A method that does it badly |
|--------------------------|------------------------------|--------------------------------|
| **the mean** | the number announced must not move | deleting the rows (if the mechanism is not MCAR) |
| **the spread** | a confidence interval, a standard deviation, a share of extreme cases | replacing with the mean: the imputed values are all **identical** |
| **the links between variables** | a model, a correlation, a cross tabulation | replacing with the mean: the link is **weakened** |

A few simple methods cover the essentials. The **mean** (or the **median**, less sensitive to extremes) fills in a single central value. The **group mean** fills in the mean of a similar group (age and channel). **Regression** predicts the value with a linear model of the other columns. The **k nearest neighbors** take the mean of the ten customers who are most alike, judging by their other columns. Let us write them in one function.

```python
from sklearn.linear_model import LinearRegression
from sklearn.impute import KNNImputer
profile = pd.read_csv(os.path.join(D, "customer_profiles.csv"))
truth = pd.read_csv(os.path.join(D, "customer_profiles_truth.csv"))
profile["age_class"] = pd.cut(profile["age"], [0, 29, 44, 59, 200], labels=["under 30", "30-44", "45-59", "60 and over"])
X = pd.get_dummies(profile[["age", "acquisition_channel", "orders_2025", "site_minutes"]], drop_first=True).astype(float)
def imputations(col):
    m, obs = profile[col].isna(), profile[col]
    res = {"mean": pd.Series(obs.mean(), index=obs.index[m]), "median": pd.Series(obs.median(), index=obs.index[m])}
    res["group mean"] = profile.groupby(["age_class", "acquisition_channel"], observed=True)[col].transform("mean")[m]
    res["regression"] = pd.Series(LinearRegression().fit(X[~m], obs[~m]).predict(X[m]), index=obs.index[m])
    A = X.join(obs); Z = (A - A.mean()) / A.std()
    res["k nearest neighbors"] = pd.Series(KNNImputer(n_neighbors=10).fit_transform(Z)[:, -1][m.values] * obs.std() + obs.mean(), index=obs.index[m])
    return res
```

To **judge** each method, we compare the imputed values with the true ones: the typical error (the root mean squared error, over the imputed cells only), the **bias** of the mean obtained after imputation, and the standard deviation of the completed column. The last row recalls the **deletion** of the missing values (keep the observed values, ignore the rest).

```python
def table(col):
    m = profile[col].isna(); true = truth.loc[m, col]; rows = []
    for name, imp in imputations(col).items():
        full = profile[col].copy(); full[m] = imp
        rows.append((name, np.sqrt(((imp - true) ** 2).mean()), full.mean() - truth[col].mean(), full.std()))
    rows.append(("deleting the missing", np.nan, profile[col].mean() - truth[col].mean(), profile[col].std()))
    print(f"truth: mean {truth[col].mean():.2f}, standard deviation {truth[col].std():.2f}")
    print(pd.DataFrame(rows, columns=["method", "typical_error", "bias_of_mean", "std_dev"]).round(2).to_string(index=False))
```

### 1.6.2 Income: a variable that is hard to predict

Let us start with annual income, missing for 17% of the customers through a MAR mechanism (section 1.1.3): it is missing more often among the under-30s and for the social media channel.

```python
table("annual_income")
```
<!--output-->
```text
truth: mean 28321.77, standard deviation 11212.22
              method  typical_error  bias_of_mean  std_dev
                mean       11188.57        218.89 10201.99
              median       11137.51       -117.17 10228.39
          group mean       10180.03        -24.14 10364.80
          regression       10079.84        -23.01 10369.30
 k nearest neighbors       10457.96        -20.77 10433.35
deleting the missing            NaN        218.89 11219.76
```

Three lessons. **First: the mean is recovered well by the methods that take age and channel into account** (a bias of about −\$20 to −\$24, against +\$219 for the simple mean and for deletion). The former correct the MAR mechanism, the latter **ignore it**. **Second: the individual error remains huge** (about \$10,000 on a mean value of \$28,000), because age, channel, and buying behavior say little about income: no method recovers a customer's value, they only respect the mean of a group. **Third: imputation flattens the spread**. With the simple mean, the standard deviation falls to \$10,202 instead of \$11,212 (−9%), because 1,039 customers receive exactly the same value; the other methods do hardly better here (\$10,228 to \$10,433), since each fills in a value from the middle of a group, never an extreme one.

![Distribution of income: the truth, then after imputation by the mean (an artificial spike) and by regression (a narrower distribution).](figures/ch01-imputation.png)

```python hide
m_inc = profile["annual_income"].isna()
imp_inc = imputations("annual_income")
inc_mean, inc_reg = profile["annual_income"].copy(), profile["annual_income"].copy()
inc_mean[m_inc], inc_reg[m_inc] = imp_inc["mean"], imp_inc["regression"]
C.fig_imputation(truth["annual_income"], inc_mean, inc_reg, "figures/ch01-imputation.png")
```

> ⚠️ **Pitfall.** An imputed table **looks complete** and therefore more reliable; it is in fact more **misleading** than a table with honest holes, because the manufactured values do not have the variability of the real ones. A standard deviation, a confidence interval, or a share of customers "at risk" computed after imputation by the mean is **underestimated**.

### 1.6.3 Spending: when the other columns know

The 2025 spending is missing for 5% of the customers, **at random** (MCAR). But, unlike income, it is very predictable from another known column: the number of orders (a correlation of 0.92 in the truth).

```python
table("spend_2025")
```
<!--output-->
```text
truth: mean 220.79, standard deviation 317.98
              method  typical_error  bias_of_mean  std_dev
                mean         286.54          0.68   311.53
              median         307.15         -5.52   312.71
          group mean         286.11          0.66   311.55
          regression         106.83          0.27   316.67
 k nearest neighbors         118.76         -0.17   316.17
deleting the missing            NaN          0.68   319.54
```

The contrast with income is striking. The methods that use the number of orders **divide the error by almost three** (\$107 for regression, \$119 for the neighbors, against \$287 for the mean) and preserve the standard deviation (\$317 and \$316, against \$318 in truth). When another column **knows** something, model-based imputation is valuable; when none knows anything, it brings almost nothing. An imputation never creates information: it **redistributes** what exists.

Finally, let us look at what imputation does to the **links**: the correlation between spending and number of orders is 0.923 in truth.

```python
md = profile["spend_2025"].isna()
print("true correlation:", round(truth["spend_2025"].corr(truth["orders_2025"]), 3), "| observed values alone:", round(profile["spend_2025"].corr(profile["orders_2025"]), 3))
for name, imp in imputations("spend_2025").items():
    full = profile["spend_2025"].copy(); full[md] = imp
    print(f"{name:24s} {full.corr(profile['orders_2025']):.3f}")
```
<!--output-->
```text
true correlation: 0.923 | observed values alone: 0.922
mean                     0.905
median                   0.902
group mean               0.905
regression               0.925
k nearest neighbors      0.924
```

The mean **weakens** the correlation (0.905 instead of 0.923: the imputed values have no link with the number of orders), while regression and the neighbors **preserve** it (0.925 and 0.924). Beware of the other side of the coin: imputation by regression **manufactures** a relationship (it uses the relationship to predict); if you then fit a model between these two variables, the relationship is partly **circular**.

### 1.6.4 Satisfaction: no method repairs MNAR

The last case is the most instructive: average satisfaction, missing for 9% of the customers **according to its own value** (section 1.1.3). No other column knows what the customer thinks.

```python
table("avg_satisfaction")
```
<!--output-->
```text
truth: mean 3.73, standard deviation 0.68
              method  typical_error  bias_of_mean  std_dev
                mean           0.83          0.02     0.64
              median           0.83          0.02     0.64
          group mean           0.82          0.02     0.64
          regression           0.82          0.02     0.64
 k nearest neighbors           0.84          0.02     0.64
deleting the missing            NaN          0.02     0.67
```

All the methods are equivalent: the individual error (about 0.83 points) is the one you would make by guessing the mean, and **all of them keep the same bias** of +0.02 points. On the mean, the damage is small. On the **share of very unhappy customers** (satisfaction of 2.5 or less), it is substantial.

```python
ms = profile["avg_satisfaction"].isna()
print("share of satisfaction ≤ 2.5: truth", round((truth["avg_satisfaction"] <= 2.5).mean() * 100, 2), "% | observed values alone", round((profile["avg_satisfaction"].dropna() <= 2.5).mean() * 100, 2), "%")
for name, imp in imputations("avg_satisfaction").items():
    full = profile["avg_satisfaction"].copy(); full[ms] = imp
    print(f"after imputation ({name}): {(full <= 2.5).mean() * 100:.2f}%")
```
<!--output-->
```text
share of satisfaction ≤ 2.5: truth 4.08 % | observed values alone 2.81 %
after imputation (mean): 2.55%
after imputation (median): 2.55%
after imputation (group mean): 2.55%
after imputation (regression): 2.55%
after imputation (k nearest neighbors): 2.55%
```

Very unhappy customers make up 4.08% of all customers in truth. The observed values alone show 2.81%, because unhappy people answer less. And **every imputation gives 2.55%**, **worse** than doing nothing: the holes are filled with central values, which are never "very unhappy". MNAR erased the information, and imputation did not find it again.

What can you do? You cannot **correct** MNAR, but you can measure how much it **matters** with a **sensitivity analysis**: assume that the nonrespondents are less satisfied than the respondents by a certain gap $\delta$, and look at what becomes of the conclusion.

```python
obs = profile["avg_satisfaction"]
for delta in (0, 0.1, 0.2, 0.3):
    full = obs.copy(); full[ms] = obs.mean() - delta
    print(f"if the nonrespondents are {delta:.1f} points less satisfied: mean {full.mean():.3f}")
print("truth:", round(truth["avg_satisfaction"].mean(), 3), "| real gap between respondents and nonrespondents:", round(obs.mean() - truth.loc[ms, "avg_satisfaction"].mean(), 3))
```
<!--output-->
```text
if the nonrespondents are 0.0 points less satisfied: mean 3.747
if the nonrespondents are 0.1 points less satisfied: mean 3.738
if the nonrespondents are 0.2 points less satisfied: mean 3.728
if the nonrespondents are 0.3 points less satisfied: mean 3.719
truth: 3.729 | real gap between respondents and nonrespondents: 0.195
```

In real life, you do not know the gap (0.195 points here, which only the built-in truth reveals); you try a plausible range and **say what becomes of the conclusion**: "with a gap between 0 and 0.3 points, average satisfaction lies between 3.72 and 3.75". If the decision changes with the assumption, you need to collect data, not impute.

> ✅ **Key takeaways.** No imputation repairs **MNAR**. For MCAR, almost all methods preserve the mean; for MAR, you need methods that use the variables on which the absence depends; for MNAR, what remains is **sensitivity analysis** and collecting more information.

### 1.6.5 Multiple imputation: stating the uncertainty

A single imputation has a fundamental flaw: the imputed value is treated **as if it were true**. The confidence intervals computed afterward are therefore **too narrow**: they ignore that 17% of the incomes are estimates. **Multiple imputation** corrects this by producing not one completed table but **several** (twenty, for example), each with imputed values **drawn at random** within the model's uncertainty. You analyze each table, then **combine** the results: the mean of the means is the estimate, and the uncertainty adds the variability inside each table to the variability **between** the tables.

> 📐 **Combination rules (Rubin).** With $m$ imputed tables, estimates $\hat Q_1,\dots,\hat Q_m$, and estimated variances $U_1,\dots,U_m$: the final estimate is $\bar Q=\frac1m\sum \hat Q_i$; the within variance is $\bar U=\frac1m\sum U_i$; the between variance is $B=\frac1{m-1}\sum(\hat Q_i-\bar Q)^2$; the total variance is $T=\bar U+\left(1+\frac1m\right)B$.

```python
from sklearn.experimental import enable_iterative_imputer
from sklearn.impute import IterativeImputer
A = X.join(profile["annual_income"]); estimates, variances = [], []
for seed in range(20):
    full = pd.Series(IterativeImputer(sample_posterior=True, random_state=seed, max_iter=10).fit_transform(A)[:, -1], index=profile.index)
    estimates.append(full.mean()); variances.append(full.var() / len(full))
estimates, variances = np.array(estimates), np.array(variances)
within, between = variances.mean(), estimates.var(ddof=1)
print("combined mean:", round(estimates.mean(), 1), "| total standard error:", round(np.sqrt(within + (1 + 1 / 20) * between), 1), "(within", round(np.sqrt(within), 1), ", between", round(np.sqrt(between), 1), ")")
```
<!--output-->
```text
combined mean: 28303.9 | total standard error: 159.3 (within 145.4 , between 63.4 )
```

Let us compare with what imputation by the mean would have given, and with the observed values alone.

```python
full = profile["annual_income"].fillna(profile["annual_income"].mean())
print("standard error after imputation by the mean:", round(full.std() / np.sqrt(len(full)), 1), "| with the observed values alone:", round(profile["annual_income"].std() / np.sqrt(profile["annual_income"].notna().sum()), 1))
```
<!--output-->
```text
standard error after imputation by the mean: 131.7 | with the observed values alone: 159.3
```

After imputation by the mean, the naive calculation finds a **standard error of \$131.70**, or 17% **less** than the \$159.30 of multiple imputation. The naive calculation **believes it is more precise than it is**. Multiple imputation, for its part, is no more precise than the observed values alone (\$159.30 as well): the other columns say little about income, so there was no precision to gain. What it does gain is a better-placed estimate: \$28,304, closer to the truth (\$28,322) than the \$28,541 obtained by deleting the rows. Multiple imputation is the reference method when you need honest intervals; it is heavier, and rarely necessary for a simple mean by group.

### 1.6.6 The missingness indicator and the final decision

One last technique, a simple one, avoids having to choose: **keep a trace of the absence**. Next to the column, you add a column `..._missing` (1 if the value was missing, 0 otherwise), and you can then impute whatever you like. The indicator gives a model the chance to **see** the absence, which is itself a piece of information. Here it is one: the customers whose satisfaction is missing are, in truth, **less satisfied** than the respondents (3.55 on average against 3.75).

```python
profile["satisfaction_missing"] = profile["avg_satisfaction"].isna().astype(int)
print("true mean satisfaction of the customers whose value is missing:", round(truth.loc[ms, "avg_satisfaction"].mean(), 2), "| of those who answered:", round(truth.loc[~ms, "avg_satisfaction"].mean(), 2))
```
<!--output-->
```text
true mean satisfaction of the customers whose value is missing: 3.55 | of those who answered: 3.75
```

Here is the decision table to keep for preparing a column with holes.

| Situation | What to do | Suitable method |
|--------------------------------|------------------------------|------------------------------|
| A logical rule gives the value | **deduce** (section 1.1.2) | logical zero, value from another column |
| Few holes (less than 5%), at random | delete or leave | means that ignore missing values |
| Holes that depend on a known variable (MAR) | impute **with** that variable | group mean, regression, neighbors |
| Another column predicts the value well | impute with a model | regression, neighbors, multiple imputation |
| You need confidence intervals | impute **several times** | multiple imputation |
| The hole depends on the missing value (MNAR) | **measure the sensitivity**, collect | missingness indicator, explicit assumptions |

> ⚠️ **Pitfall.** Never impute **before** separating the training set from the test set, when the imputation serves a prediction model: computing the mean over the whole table leaks information from the test set into the training set. Imputation is learned on the training set and applied to the test set (this is what a *pipeline* does).

> 📒 **Practice.** Workbook, chapter 1: application 1.8, exercises 1.11 and 1.12.
