## 1.4 Variable selection and model comparison

> 💡 **Intuition.** Faced with ten possible variables, which ones should you keep? Keeping them all seems prudent, but every useless variable adds **noise** to the estimation (the standard errors grow) and can lead to worse predictions than a simpler model would give. Conversely, leaving out a useful variable can introduce a **bias**. Choosing a model means finding the right compromise between **too simple** (it misses real effects) and **too complex** (it fits the chance features of the sample: this is *overfitting*). There are objective tools for this: information criteria (AIC, BIC), cross-validation, nested tests.

To have more variables to choose from, we add to the previous data the **satisfaction survey ratings**, from the file `data/satisfaction_survey.csv`: 60% of the customers answered it (at random), with eight questions rated from 1 to 5. Questions q1 to q4 are about the **products**, q5 to q8 about **service and delivery**; we turn them into two average scores.

```python hide
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from sklearn.model_selection import KFold
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, INK, MUTED, RED = "#2a78d6", "#eb6834", "#1baf7a", "#0b0b0b", "#898781", "#e34948"
STYLE = {"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e1e0d9",
         "grid.linewidth": 0.6, "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb",
         "savefig.facecolor": "#fcfcfb", "font.size": 10, "axes.edgecolor": "#c3c2b7"}
plt.rcParams.update(STYLE)

customers = pd.read_csv("data/customers.csv")
df = customers[customers["orders_per_year"] > 0].copy()
df["channel"] = pd.Categorical(df["acquisition_channel"], categories=["Shop", "Website", "Social"])
df["a"] = df["age"] - 36
df["log_order"] = np.log(df["average_order"])

survey = pd.read_csv("data/satisfaction_survey.csv")
survey["product_score"] = survey[["q1", "q2", "q3", "q4"]].mean(axis=1)
survey["service_score"] = survey[["q5", "q6", "q7", "q8"]].mean(axis=1)
dfs = df.merge(survey[["customer_id", "product_score", "service_score"]], on="customer_id")   # active customers who answered
print(len(survey), "survey respondents |", len(df), "active customers |", len(dfs), "active customers who answered")
print(dfs[["product_score", "service_score", "a"]].describe().round(2).loc[["mean", "std", "min", "max"]].to_string())
```
<!--output-->
```text
1212 survey respondents | 1740 active customers | 1076 active customers who answered
      product_score  service_score      a
mean           3.64           3.55   0.17
std            0.69           0.74  10.51
min            1.25           1.25 -18.00
max            5.00           5.00  37.00
```

We will work on these customers (table **`dfs`**): the active customers who answered the survey (1,212 respondents, of whom 1,076 are active customers). The question is: which variables (age, channel, city, welcome offer, product and service scores, curvature in age…) deserve a place in the model of the log order value?

### 1.4.1 Overfitting: fitting better is not predicting better

Recall what is at stake (volume I, chapter 3: bias and variance of an estimator). A very flexible model hugs the training data, noise included. To **see** it, let us run an experiment: we draw **40 customers** at random to train a polynomial model in age of degree 0, 1, 2…, 8, and we measure the error on the customers **not used** for training. We repeat this 300 times and average.

```python hide
z = ((df["age"] - 36) / 10).to_numpy()                 # age centered and scaled (avoids numerical trouble with powers)
yy = df["log_order"].to_numpy()
rng = np.random.default_rng(21)
degrees = np.arange(0, 9)
err_train, err_test = np.zeros((300, len(degrees))), np.zeros((300, len(degrees)))
for r in range(300):
    idx = rng.permutation(len(z))
    tr, te = idx[:40], idx[40:]
    for j, d in enumerate(degrees):
        coef = np.polyfit(z[tr], yy[tr], d)
        err_train[r, j] = np.mean((yy[tr] - np.polyval(coef, z[tr])) ** 2)
        err_test[r, j] = np.mean((yy[te] - np.polyval(coef, z[te])) ** 2)
res = pd.DataFrame({"degree": degrees, "training error": err_train.mean(axis=0), "error on new customers": err_test.mean(axis=0)})
print(res.round(4).to_string(index=False))

fig, ax = plt.subplots(figsize=(6.8, 4.2))
ax.plot(degrees, err_train.mean(axis=0), "o-", color=BLUE, lw=2)
ax.plot(degrees, err_test.mean(axis=0), "o-", color=ORANGE, lw=2)
ax.text(3.0, 0.108, "error on the training customers", color=BLUE, ha="left", va="center")
ax.text(0.1, 0.228, "error on\nnew customers", color=ORANGE, ha="left", va="center")
ax.text(4.5, 0.33, "beyond degree 4, the error\nexplodes (axis cut off):\n1.44 at degree 5,\nmore than 12,000 at degree 8", color=ORANGE, ha="left", va="center")
ax.set_xlabel("degree of the polynomial in age (model complexity)")
ax.set_ylabel("mean squared error")
ax.set_xlim(-0.3, 8.5)
ax.set_ylim(0.10, 0.42)
plt.savefig("figures/ch01-overfitting.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
 degree  training error  error on new customers
      0          0.1610                  0.1684
      1          0.1490                  0.1629
      2          0.1454                  0.1696
      3          0.1423                  0.1853
      4          0.1389                  0.2958
      5          0.1353                  1.4399
      6          0.1311                 50.3002
      7          0.1261                612.0571
      8          0.1220              12583.0488
figure saved
```

![Training error (blue) and error on new customers (orange) by degree of the polynomial, with 40 training customers. The training error only ever goes down; the prediction error is smallest at degree 1, then explodes (axis cut off).](figures/ch01-overfitting.png)

This is the classic picture of **overfitting**. The error on the training data (blue) **can only go down** as we add parameters. The error on new data (orange) reaches its minimum for a **simple** model (**degree 1**, with an error of 0.163: age explains only a small part of the variation, and the true relationship is linear), then **climbs back up**, gently at first, then at a **dizzying** rate: 1.44 at degree 5 and more than 12,000 at degree 8. This explosion comes from the fact that high-degree polynomials, fitted on 40 customers, swing wildly as soon as we leave the dense region of the data (some test customers have ages far more extreme than those in the training set): this is overfitting in its most spectacular form. The gap between the two curves measures the **optimism** of the training error. Remember: *you can never judge a model on the data that were used to fit it*; you need a measure corrected for optimism (information criteria) or a measure on data set aside (validation).

### 1.4.2 Information criteria: AIC and BIC

We want a score that rewards a good fit but **penalizes complexity**. The adjusted $R^2$ (1.1.6) is one, but statistics has something better to offer: criteria based on the **likelihood**.

> 📐 **The likelihood of the Gaussian linear model.** Under H5, the $y_i$ are independent with distribution $\mathcal N(\mathbf x_i^\top\boldsymbol\beta,\sigma^2)$. The log-likelihood is
> $$\ell(\boldsymbol\beta,\sigma^2)=-\frac n2\log(2\pi\sigma^2)-\frac{1}{2\sigma^2}\|\mathbf y-\mathbf X\boldsymbol\beta\|^2 .$$
> Maximizing it in $\boldsymbol\beta$ amounts to **minimizing the least squares**: the maximum likelihood estimator is $\hat{\boldsymbol\beta}$ (volume I, section 3.2.5). In $\sigma^2$, we get $\hat\sigma^2_{\text{ML}}=\text{RSS}/n$ (a factor $1/n$ and not $1/(n-p)$: the maximum likelihood estimator is biased, as we saw in 1.1.5). Substituting, the maximum value of the log-likelihood is
> $$\hat\ell=-\frac n2\Big(\log(2\pi)+\log\frac{\text{RSS}}n+1\Big).$$

We then penalize by the **number of estimated parameters** $k$. By convention (that of `statsmodels`), we count the $p$ coefficients: $k=p$. (Some software also counts $\sigma^2$, so $k=p+1$: this adds the **same constant** to every model, 2 for the AIC and $\log n$ for the BIC, without changing any ranking; but two programs may display different values for the same model.)

$$\boxed{\text{AIC}=-2\hat\ell+2k},\qquad\boxed{\text{BIC}=-2\hat\ell+k\log n}.$$

**Smaller = better.** The two criteria have the same form (fit + penalty), with a penalty per parameter of **2** for the AIC and $\log n$ for the BIC. As soon as $n\ge8$, $\log n>2$: the BIC is **stricter**, and so it tends to choose smaller models.

> 💡 **Where do they come from?** (1) The **AIC** (Akaike) estimates, up to a constant, the expected **predictive quality** of the model on new data: $-2\hat\ell$ is too optimistic (it is the training error), and one can show (asymptotically) that the average optimism is about $2k$, hence the correction. It aims at **prediction**. (2) The **BIC** (Schwarz) approximates the *posterior* probability of a model in a Bayesian approach (chapter 6); it is **consistent**: if the true model is among the candidates, it finds it with a probability that tends to 1 as $n$ grows, which the AIC does not guarantee (it tends to keep a few variables too many). The two may disagree: that is normal, they do not aim at the same thing.

For the age + channel model fitted on `dfs`, the calculation by hand gives a log-likelihood of −431.47, an AIC of 870.94 and a BIC of 890.87: exactly the `statsmodels` values.

```python hide
m_ex = smf.ols("log_order ~ a + C(channel)", data=dfs).fit()
n, p = m_ex.model.exog.shape
rss = m_ex.ssr
ll = -n / 2 * (np.log(2 * np.pi) + np.log(rss / n) + 1)
k = p                                                   # statsmodels convention: sigma² is not counted
print(f"log-likelihood: by hand = {ll:.3f} | statsmodels = {m_ex.llf:.3f}")
print(f"AIC: by hand = {-2*ll + 2*k:.3f} | statsmodels = {m_ex.aic:.3f}")
print(f"BIC: by hand = {-2*ll + k*np.log(n):.3f} | statsmodels = {m_ex.bic:.3f}")
```
<!--output-->
```text
log-likelihood: by hand = -431.472 | statsmodels = -431.472
AIC: by hand = 870.944 | statsmodels = 870.944
BIC: by hand = 890.868 | statsmodels = 890.868
```

> ⚠️ **Two precautions.** (1) You can compare the AIC/BIC of two models only if they are fitted **on exactly the same data and with the same response variable** (comparing the AIC of a model for $y$ with that of a model for $\log y$ makes no sense without a correction). (2) The absolute value of an AIC means nothing; only the **differences** count. A difference of less than 2 is negligible; of more than 10, very strong.

### 1.4.3 Cross-validation

Information criteria rest on assumptions (a well-specified model, a large sample). **Cross-validation** is more direct: we **simulate** prediction on new data by setting part of the data aside.

**$K$-fold.** We split the sample into $K$ groups (*folds*) of equal size (typically $K=10$). For each fold, we fit the model on the other $K-1$ and measure the prediction error on the fold left out. The average of the errors estimates the generalization error.

**Leave-one-out and the PRESS formula.** If $K=n$ (one customer per fold), we speak of *leave-one-out*. For linear regression, there is no need to run $n$ fits:

> 📐 **Theorem (PRESS).** The prediction error for observation $i$ by the model fitted **without it** is $y_i-\mathbf x_i^\top\hat{\boldsymbol\beta}_{(i)}=\dfrac{\hat\varepsilon_i}{1-h_{ii}}$. The sum of squares $\text{PRESS}=\sum_i\big(\hat\varepsilon_i/(1-h_{ii})\big)^2$ is therefore obtained **with a single fit**.
> *Proof.* We saw (1.3.4) that $\hat{\boldsymbol\beta}-\hat{\boldsymbol\beta}_{(i)}=(\mathbf X^\top\mathbf X)^{-1}\mathbf x_i\,\hat\varepsilon_i/(1-h_{ii})$. Multiply on the left by $\mathbf x_i^\top$: $\mathbf x_i^\top\hat{\boldsymbol\beta}-\mathbf x_i^\top\hat{\boldsymbol\beta}_{(i)}=h_{ii}\hat\varepsilon_i/(1-h_{ii})$. So $y_i-\mathbf x_i^\top\hat{\boldsymbol\beta}_{(i)}=\hat\varepsilon_i+h_{ii}\hat\varepsilon_i/(1-h_{ii})=\hat\varepsilon_i/(1-h_{ii})$. $\square$

A high-leverage customer is poorly predicted when left out, hence the divisor $1-h_{ii}$: the "honest" error is larger than the raw residual. An explicit loop of $n=1{,}076$ fits (one per customer left out) gives the same result as the formula: PRESS = 141.52, compared with the more optimistic residual sum of squares of 140.49.

```python hide
Xb, yb = m_ex.model.exog, m_ex.model.endog
h = m_ex.get_influence().hat_matrix_diag
press_formula = np.sum((m_ex.resid / (1 - h)) ** 2)
loo = np.empty(len(yb))
for i in range(len(yb)):                                           # n fits, one per customer left out
    mask = np.arange(len(yb)) != i
    b_i = np.linalg.lstsq(Xb[mask], yb[mask], rcond=None)[0]
    loo[i] = yb[i] - Xb[i] @ b_i
print(f"PRESS (formula, 1 fit)   = {press_formula:.4f}")
print(f"PRESS (loop, {len(yb)} fits) = {np.sum(loo**2):.4f}")
print(f"training sum of squares (RSS) = {rss:.4f}  <- more optimistic")
```
<!--output-->
```text
PRESS (formula, 1 fit)   = 141.5167
PRESS (loop, 1076 fits) = 141.5167
training sum of squares (RSS) = 140.4879  <- more optimistic
```

For $K$-fold cross-validation, we write a small function (10 folds). **An important rule: use the same folds for all the models being compared** (a paired comparison). For the age + channel model, the cross-validation RMSE (root mean squared error) is 0.3629, versus 0.3613 on the training data.

```python hide
def cv_rmse(formula, data, K=10, seed=0):
    """K-fold cross-validation RMSE (on the log order value scale), same folds for every model."""
    kf = KFold(n_splits=K, shuffle=True, random_state=seed)
    errors = []
    for tr, te in kf.split(data):
        m = smf.ols(formula, data=data.iloc[tr]).fit()
        pred = np.asarray(m.predict(data.iloc[te]))
        if pred.size == 1:                                       # constant-only model: predict returns a single number
            pred = np.repeat(pred, len(te))
        errors.append(data.iloc[te]["log_order"].to_numpy() - pred)
    e = np.concatenate(errors)
    return np.sqrt(np.mean(e ** 2))

print("10-fold cross-validation RMSE, model log_order ~ a + C(channel):", round(cv_rmse("log_order ~ a + C(channel)", dfs), 4))
print("training RMSE                                                  :", round(np.sqrt(rss / n), 4))
```
<!--output-->
```text
10-fold cross-validation RMSE, model log_order ~ a + C(channel): 0.3629
training RMSE                                                  : 0.3613
```

### 1.4.4 Comparing several models on the survey data

Let us put the tools to the test. Here are eight candidate models, from the simplest to the most loaded:

| | Variables |
|---|---|
| **M0** | constant only |
| **M1** | age |
| **M2** | age + channel |
| **M3** | age + channel + product score |
| **M4** | M3 + service score |
| **M5** | M3 + city + welcome offer |
| **M6** | M3 + age² + age × channel interaction |
| **M7** | everything: age, age², channel, city, offer, scores, interactions |

```python hide
dfs = dfs.copy()
dfs["a2"] = dfs["a"] ** 2
candidates = {
    "M0": "log_order ~ 1",
    "M1": "log_order ~ a",
    "M2": "log_order ~ a + C(channel)",
    "M3": "log_order ~ a + C(channel) + product_score",
    "M4": "log_order ~ a + C(channel) + product_score + service_score",
    "M5": "log_order ~ a + C(channel) + product_score + C(city) + welcome_offer",
    "M6": "log_order ~ a * C(channel) + a2 + product_score",
    "M7": "log_order ~ a * C(channel) + a2 + C(city) + welcome_offer + product_score + service_score",
}
rows, fits = [], {}
for name, f in candidates.items():
    m = smf.ols(f, data=dfs).fit()
    fits[name] = m
    h = m.get_influence().hat_matrix_diag
    rows.append({"model": name, "parameters p": int(m.df_model) + 1, "R²": m.rsquared, "adj. R²": m.rsquared_adj,
                 "AIC": m.aic, "BIC": m.bic, "RMSE train": np.sqrt(m.mse_resid * m.df_resid / m.nobs),
                 "RMSE LOO (PRESS)": np.sqrt(np.mean((m.resid / (1 - h)) ** 2)), "RMSE CV10": cv_rmse(f, dfs)})
table = pd.DataFrame(rows).set_index("model")
with pd.option_context("display.width", 200):
    print(table.round(4).to_string())
print()
for crit in ["adj. R²", "AIC", "BIC", "RMSE LOO (PRESS)", "RMSE CV10"]:
    best = table[crit].idxmax() if crit == "adj. R²" else table[crit].idxmin()
    print(f"best model according to {crit:18s}: {best}")
```
<!--output-->
```text
       parameters p      R²  adj. R²        AIC        BIC  RMSE train  RMSE LOO (PRESS)  RMSE CV10
model                                                                                              
M0                1  0.0000   0.0000  1082.3441  1087.3251      0.3997            0.4001     0.4005
M1                2  0.0663   0.0654  1010.5132  1020.4752      0.3863            0.3870     0.3872
M2                4  0.1829   0.1807   870.9438   890.8679      0.3613            0.3627     0.3629
M3                5  0.2542   0.2514   774.7862   799.6912      0.3452            0.3469     0.3478
M4                6  0.2567   0.2532   773.1610   803.0470      0.3446            0.3466     0.3474
M5               11  0.2548   0.2478   785.8815   840.6726      0.3451            0.3487     0.3503
M6                8  0.2549   0.2500   779.7843   819.6323      0.3451            0.3476     0.3485
M7               15  0.2582   0.2484   788.9871   863.7021      0.3443            0.3491     0.3506

best model according to adj. R²           : M4
best model according to AIC               : M4
best model according to BIC               : M3
best model according to RMSE LOO (PRESS)  : M4
best model according to RMSE CV10         : M4
```

```python
print(table[["parameters p", "adj. R²", "AIC", "BIC", "RMSE CV10"]].round(3))
```
<!--output-->
```text
       parameters p  adj. R²       AIC       BIC  RMSE CV10
model                                                      
M0                1    0.000  1082.344  1087.325      0.400
M1                2    0.065  1010.513  1020.475      0.387
M2                4    0.181   870.944   890.868      0.363
M3                5    0.251   774.786   799.691      0.348
M4                6    0.253   773.161   803.047      0.347
M5               11    0.248   785.882   840.673      0.350
M6                8    0.250   779.784   819.632      0.349
M7               15    0.248   788.987   863.702      0.351
```

Let us read this table methodically.

- The **$R^2$ and the training RMSE** improve (or stay equal) every time variables are added: they always recommend the biggest model (M7). They are not selection criteria.
- The **corrected criteria** (AIC, BIC, adjusted $R^2$, cross-validation) stop improving well before that. Remember the orders of magnitude: adding the **product score** (M2 → M3) is a huge gain, adding the **service score** (M3 → M4) is marginal, and everything that comes after (city, offer, age², interactions) brings **nothing** (or even makes things worse).
- The **BIC**, which is stricter, picks model **M3**. The other criteria (AIC, adjusted $R^2$, PRESS, cross-validation) pick **M4**, which adds the service score, but **only just**: the AIC of M4 is 1.6 points below that of M3 (a difference of less than 2: negligible, by the rule in 1.4.2), and the cross-validation RMSE goes from 0.3478 to 0.3474. So M3 and M4 predict practically equally well; at equal predictive quality, we **prefer the simpler one** (the principle of parsimony), as the BIC does. The two out-of-sample measures (PRESS and CV10) are very close to each other, which is reassuring about the reliability of the ranking.

**Nested tests** (1.2.3) answer precise questions about models where one contains the other:

```python hide
print("M2 -> M3 (adding the product score):")
print(sm.stats.anova_lm(fits["M2"], fits["M3"]).round(4).iloc[:, [0, 2, 4, 5]].to_string())
print("\nM3 -> M4 (adding the service score):")
print(sm.stats.anova_lm(fits["M3"], fits["M4"]).round(4).iloc[:, [0, 2, 4, 5]].to_string())
print("\nM3 -> M5 (adding the city and the welcome offer, 6 parameters):")
print(sm.stats.anova_lm(fits["M3"], fits["M5"]).round(4).iloc[:, [0, 2, 4, 5]].to_string())
print("\nM3 -> M6 (age² and interactions, 3 parameters):")
print(sm.stats.anova_lm(fits["M3"], fits["M6"]).round(4).iloc[:, [0, 2, 4, 5]].to_string())
```
<!--output-->
```text
M2 -> M3 (adding the product score):
   df_resid  df_diff         F  Pr(>F)
0    1072.0      0.0       NaN     NaN
1    1071.0      1.0  102.2966     0.0

M3 -> M4 (adding the service score):
   df_resid  df_diff       F  Pr(>F)
0    1071.0      0.0     NaN     NaN
1    1070.0      1.0  3.6111  0.0577

M3 -> M5 (adding the city and the welcome offer, 6 parameters):
   df_resid  df_diff       F  Pr(>F)
0    1071.0      0.0     NaN     NaN
1    1065.0      6.0  0.1493  0.9892

M3 -> M6 (age² and interactions, 3 parameters):
   df_resid  df_diff       F  Pr(>F)
0    1071.0      0.0     NaN     NaN
1    1068.0      3.0  0.3316  0.8025
```

The product score is highly significant ($F\approx102$); the service score is **borderline** ($F\approx3.6$, p-value of 0.058); the city and the welcome offer (p-value of 0.99), and the curvature in age and the interactions (0.80), have **no** detectable effect. This is consistent with the information criteria: *two different methods, the same conclusion*. The case of the service score illustrates the tension between AIC and BIC well: its $t$ statistic, about 1.9, is above the threshold $\sqrt2\approx1.41$ that the AIC applies implicitly (an extra parameter is kept if $t^2>2$, roughly) but not above the BIC's threshold $\sqrt{\log n}\approx2.6$ for $n\approx1000$.

### 1.4.5 Automatic selection, and why you should be wary of it

With many variables, comparing by hand becomes impossible, hence the temptation of automatic procedures: **forward** selection (start from nothing and add, at each step, the variable that improves the model most), **backward** selection, **stepwise** selection, or **all subsets**. They are convenient, but they raise a **deep statistical** problem: *the final model is chosen from the data, and then its p-values are read as if it had been chosen in advance.* The p-values and intervals of the final model are therefore **too optimistic**.

A simulation shows it. We generate $n=100$ observations of a response variable $y$ that has **no link whatsoever** with 20 explanatory variables (all pure noise). We apply forward selection by p-value (add the most significant variable as long as its p-value is below 0.05). How many "discoveries" will the method make? We repeat this 500 times.

```python hide
def forward_selection(X, y, alpha=0.05):
    """Forward selection by p-value. X: n x q matrix without a constant. Returns the list of selected columns."""
    n, q = X.shape
    selected = []
    while len(selected) < q:
        best, p_min = None, 1.0
        for j in range(q):
            if j in selected:
                continue
            Z = np.column_stack([np.ones(n), X[:, selected + [j]]])
            b, _, _, _ = np.linalg.lstsq(Z, y, rcond=None)
            e = y - Z @ b
            s2 = e @ e / (n - Z.shape[1])
            se = np.sqrt(s2 * np.linalg.inv(Z.T @ Z)[-1, -1])
            pj = 2 * stats.t.sf(abs(b[-1] / se), n - Z.shape[1])
            if pj < p_min:
                best, p_min = j, pj
        if best is None or p_min >= alpha:
            break
        selected.append(best)
    return selected

def ols_pvalues(X, y):
    Z = np.column_stack([np.ones(len(y)), X])
    b = np.linalg.lstsq(Z, y, rcond=None)[0]
    e = y - Z @ b
    s2 = e @ e / (len(y) - Z.shape[1])
    se = np.sqrt(s2 * np.diag(np.linalg.inv(Z.T @ Z)))
    return 2 * stats.t.sf(np.abs(b / se), len(y) - Z.shape[1])[1:], 1 - (e @ e) / np.sum((y - y.mean()) ** 2)

rng = np.random.default_rng(99)
R, n_obs, q = 500, 100, 20
n_selected, r2_final, sig_final, sig_honest, n_honest = [], [], [], [], []
for _ in range(R):
    X = rng.normal(size=(n_obs, q)); y = rng.normal(size=n_obs)            # y is independent of all of X
    sel = forward_selection(X, y)
    n_selected.append(len(sel))
    if sel:
        pv, r2 = ols_pvalues(X[:, sel], y)
        r2_final.append(r2); sig_final.append(np.mean(pv < 0.05))
    # honest procedure: choose on the first 50, test on the other 50
    sel_h = forward_selection(X[:50], y[:50])
    if sel_h:
        pv_h, _ = ols_pvalues(X[50:][:, sel_h], y[50:])
        sig_honest.append(np.sum(pv_h < 0.05)); n_honest.append(len(sel_h))
n_selected = np.array(n_selected)
print(f"y is pure noise, independent of the {q} explanatory variables (n = {n_obs}).")
print(f"share of datasets where at least one variable is \"discovered\": {np.mean(n_selected > 0):.1%}  (theory for a single step: 1 - 0.95^20 = {1 - 0.95**20:.1%})")
print(f"average number of variables selected: {n_selected.mean():.2f}")
print(f"average R² of the final model (when it is not empty): {np.mean(r2_final):.3f}  although the true R² is 0")
print(f"share of coefficients \"significant at 5%\" in the final model: {np.mean(sig_final):.1%}  (misleading: they were chosen FOR being so)")
print(f"honest procedure (choose on half A, test on half B): {np.sum(sig_honest) / np.sum(n_honest):.1%} significant among the selected variables (≈ 5% expected)")
```
<!--output-->
```text
y is pure noise, independent of the 20 explanatory variables (n = 100).
share of datasets where at least one variable is "discovered": 63.4%  (theory for a single step: 1 - 0.95^20 = 64.2%)
average number of variables selected: 1.09
average R² of the final model (when it is not empty): 0.093  although the true R² is 0
share of coefficients "significant at 5%" in the final model: 100.0%  (misleading: they were chosen FOR being so)
honest procedure (choose on half A, test on half B): 5.6% significant among the selected variables (≈ 5% expected)
```

In nearly two thirds of the datasets, the procedure "discovers" at least one explanatory variable, when there are **none** to find. The $R^2$ of the final model is clearly positive (about 0.09 on average, although the true value is 0). And in the final model, the selected coefficients **all** appear significant, which is misleading: they were kept only because they were. The "honest" procedure, which **separates** the data used to choose from the data used to test, comes back to an error rate close to the expected 5%.

> ⚠️ **The flaws of automatic selection.** (1) The **p-values and intervals** of the final model are **too optimistic** (selection bias). (2) The selected coefficients are **inflated** in absolute value (we keep those that happen to be large). (3) The result is **unstable**: another sample gives another model. (4) The procedures do not know what the variables **mean**: you may remove an essential confounder. (5) The more models you try, the more likely you are to find a "good" one by chance (this is the multiple testing problem of volume I, section 3.5.5).

> 💡 **Good practice.** (1) **Start with domain knowledge**: which variables make sense? (2) Fix the candidate models **in advance**, keep them few, and compare them by AIC/BIC and cross-validation. (3) If you must explore many variables, **set aside a test sample** *before* you start, and use it only **once**, at the end. (4) For prediction with many variables, prefer **regularization** (section 1.5), which selects more stably. (5) Describe honestly everything that was tried.

### 1.4.6 Verdict: recovering the truth

We have a luxury: the data are simulated, so we know the true model (details in the documentation of `build/shop_data2.py`). The active customers were produced by

$$\log(\text{order value})=4.00+0.008\,(\text{age}-36)+\delta_{\text{channel}}+0.12\,F_1+\varepsilon,\qquad\varepsilon\sim\mathcal N(0,\,0.35^2),$$

with $\delta=+0.22$ for the Shop, $+0.05$ for the Website and $-0.12$ for Social. Here $F_1$ is an unobserved **"taste for the products"** (mean 0, standard deviation 1); neither the city, nor the welcome offer, nor the service score **plays any part** in the order value. Let us compare with model M3, chosen by the BIC:

```python hide-code
m3 = fits["M3"]
ci = m3.conf_int()
true_website, true_social = 0.05 - 0.22, -0.12 - 0.22        # Website and Social effects RELATIVE to the Shop
true = {"Intercept": np.nan, "C(channel)[T.Website]": true_website, "C(channel)[T.Social]": true_social, "a": 0.008}
comp = pd.DataFrame({"estimate (M3)": m3.params, "95% CI low": ci[0], "95% CI high": ci[1]})
comp["truth"] = pd.Series(true)
comp["CI contains the truth?"] = [("yes" if (lo <= v <= hi) else "no") if not np.isnan(v) else "—" for lo, hi, v in zip(comp["95% CI low"], comp["95% CI high"], comp["truth"])]
print(comp.round(4).to_string())
```
<!--output-->
```text
                       estimate (M3)  95% CI low  95% CI high  truth CI contains the truth?
Intercept                     3.6543      3.5385       3.7701    NaN                      —
C(channel)[T.Website]        -0.1573     -0.2114      -0.1032 -0.170                    yes
C(channel)[T.Social]         -0.3519     -0.4045      -0.2993 -0.340                    yes
a                             0.0097      0.0078       0.0117  0.008                    yes
product_score                 0.1557      0.1255       0.1859    NaN                      —
```

```python hide
print("In M7 (the \"everything\" model), p-values of the variables with no real effect:")
print(fits["M7"].pvalues[["C(city)[T.City A]", "C(city)[T.City B]", "C(city)[T.City C]", "C(city)[T.City D]", "C(city)[T.City E]", "welcome_offer", "a2", "a:C(channel)[T.Website]", "a:C(channel)[T.Social]", "service_score"]].round(3).to_string())
```
<!--output-->
```text
In M7 (the "everything" model), p-values of the variables with no real effect:
C(city)[T.City A]          0.901
C(city)[T.City B]          0.934
C(city)[T.City C]          0.526
C(city)[T.City D]          0.808
C(city)[T.City E]          0.883
welcome_offer              0.788
a2                         0.300
a:C(channel)[T.Website]    0.826
a:C(channel)[T.Social]     0.972
service_score              0.051
```

The effects of the **channel** and of **age** are recovered: the 95% intervals contain the true values (−0.17 for the Website, −0.34 for Social, +0.008 per year of age). The method did discard the variables with **no real effect** (city, offer, curvature, interactions: in the "everything" model M7, their p-values range from 0.30 to 0.97). The intercept cannot be compared directly, because in M3 it corresponds to a product score of 0 (an impossible value on a scale from 1 to 5): a good example of why variables should be **centered** if we want to interpret the constant.

That leaves the case of the **service score**: it has no direct effect in the true model of the order value, and yet the AIC and cross-validation **keep** it, only just, with a $t$ statistic of about 1.9. A plausible reason is the correlation between the "product" and "service" factors in the population (a correlation of 0.3 between $F_1$ and $F_2$): since the product score measures $F_1$ imperfectly, the service score carries a little extra information about $F_1$, and therefore about the order value. It is also a reminder that **an association is not an effect**.

**One last point, about the product score.** The true effect is **0.12 per standard deviation of $F_1$**. But the estimated coefficient (about 0.16) is an effect **per rating point**, which is something else: the average rating is an **imperfect** reflection of $F_1$ (each question is noisy). The ratings were simulated (generator `build/shop_data2.py`) as

$$q_j\approx3.6+0.95\,\Big(\lambda_jF_1+\sqrt{1-\lambda_j^2}\;\eta_j\Big),\qquad\lambda_j=0.8;\ 0.7;\ 0.75;\ 0.6 .$$

A direct calculation from this formula predicts the coefficient we should expect **per rating point**:

```python hide
lam = np.array([0.80, 0.70, 0.75, 0.60])
var_noise = np.mean(1 - lam**2) / 4                       # noise variance of the mean of 4 questions (in units of F1)
loading = lam.mean()                                       # average weight of F1 in the mean of the questions
reliability = loading**2 / (loading**2 + var_noise)        # share of the variance of the score that comes from F1
cov_F_score = 0.95 * loading
var_score = 0.95**2 * (loading**2 + var_noise)
slope_F_on_score = cov_F_score / var_score                 # E[F1 | score] = slope * (score - mean)
print(f"reliability of the product score: {reliability:.2f}")
print(f"expected effect per rating point: 0.12 x {slope_F_on_score:.3f} = {0.12 * slope_F_on_score:.3f}   | estimated in M3: {m3.params['product_score']:.3f}  (95% CI: [{ci.loc['product_score', 0]:.3f}, {ci.loc['product_score', 1]:.3f}])")
```
<!--output-->
```text
reliability of the product score: 0.81
expected effect per rating point: 0.12 x 1.192 = 0.143   | estimated in M3: 0.156  (95% CI: [0.125, 0.186])
```

The expected value (0.143) falls **inside** the confidence interval (0.125 to 0.186). **Reliability** (the share of the variance of the score that comes from the true factor, about 0.8) is a general notion: when an explanatory variable is measured with noise, its coefficient is **attenuated** compared with the effect of the "true" quantity (*measurement error*). Here, the change of scale (per rating point rather than per standard deviation of $F_1$) hides this effect, but it is there.

> 🧪 **One last subtlety (optional, but honest).** We observe the order value only for **active** customers (those who ordered), and in the simulation activity itself depends on $F_1$ (a taste for the products increases the number of orders). By keeping only the active customers, we make a **selection** that could slightly bias the relationship between the ratings and the order value. Here the bias is small and invisible within the intervals; but in practice, restricting a sample on a variable linked to the response is a classic source of bias. Section 2.6 (zero-inflated models) will show how to model active and inactive customers together.

> 📒 **Practice.** Workbook, chapter 1: applications 1.6 and 1.7, exercise 1.7.

> ✅ **Key takeaways (1.4).**
> - A more complex model always fits the **training** data better (increasing $R^2$) but not necessarily **new** data: this is **overfitting**.
> - **AIC** $=-2\hat\ell+2k$ aims at prediction; **BIC** $=-2\hat\ell+k\log n$ is stricter and consistent. Compare models on the same data and the same response; only the **differences** count.
> - **Cross-validation** estimates the error on new data; for linear regression, leave-one-out comes from a single fit: $\text{PRESS}=\sum_i(\hat\varepsilon_i/(1-h_{ii}))^2$.
> - **Nested $F$ tests** compare two models where one contains the other.
> - **Automatic selection** manufactures "discoveries" out of noise, inflates the coefficients and makes the p-values misleading: fix the candidate models in advance, separate choosing from testing, and explain what was tried.
> - On our data, the criteria recover the truth: age, channel and product score matter; city, welcome offer and curvature have no effect.
