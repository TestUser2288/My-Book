## 4.1 Encoding, scaling, transformations

A model only handles **numbers**. But a customer table contains cities, channels, missing values, amounts that range from \$5 to \$3,000, ages, 0/1 indicators. Going from that table to the array of numbers the model will consume is called **preprocessing**. This section details its four main operations: encoding categories, putting the features on a comparable scale, correcting skewed distributions, and handling missing values. The last subsection shows how to put it all together **without leakage**.

### 4.1.1 Two families of models, two sets of needs

Before learning how to transform, let us ask **when it is necessary**. When it comes to preprocessing, models fall into two very different families.

- Models **based on distances or penalties** (k-nearest neighbors, SVMs, regularized logistic regression, neural networks) compare features with one another through sums of squares. If one feature is expressed in dollars (from 0 to 3,000) and another in number of tickets (from 0 to 8), the first one crushes the other: the **scale** decides, without anyone having wanted it to.
- **Tree-based** models (trees, forests, boosting) only ever **compare a feature with a threshold**. Multiplying a feature by 1,000, or applying an increasing transformation such as the logarithm, changes none of the "less than?" comparisons: the possible partitions are the same. They are therefore **insensitive to scale and to monotonic transformations**. On the other hand, they do not easily "see" that a ratio of two features matters, and most implementations cannot read a text category (some, such as `HistGradientBoosting`, LightGBM or CatBoost, accept features declared as categorical).

This observation guides everything else: we choose the preprocessing **according to the model**, not once and for all.

### 4.1.2 Encoding a categorical feature

A **categorical feature** (the city, the acquisition channel, the preferred product category) must be translated into numbers. Four methods cover almost every case, plus a fifth one for very large numbers of levels.

**One-hot encoding.** We create one 0/1 column per level: for the channel, `channel_Shop`, `channel_Website`, `channel_Social`. A customer of the shop is $(1,0,0)$. This is the default method for linear models: each level gets its own coefficient, with no imposed order. Its flaws appear when there are many levels: 20 cities give 20 columns, 2,000 zip codes would give 2,000, almost all of them empty, and trees lose efficiency by fragmenting the information.

**Ordinal encoding.** We replace each level with an integer (1, 2, 3…). It is only correct if the levels have a **natural order** ("never / sometimes / often"). Applied to cities, it invents an order that does not exist: a linear model would believe that city 3 lies "between" cities 2 and 4.

**Frequency encoding.** We replace each level with its **frequency** in the training set (the share of customers who live there). A single column, no leakage of the target, but the information "large or small city" gets mixed up with everything else.

**Target encoding.** We replace each level with the **mean of the target** observed in that level: for the city, the churn rate of the customers who live there. It is powerful (a single column, which directly contains the useful information), but it is also **the most classic source of data leakage** in preprocessing. Let us see why.

**The hashing trick.** When a feature has thousands or even millions of levels (product identifiers, words), we apply a **hash function** to the name of the level, take the result modulo $m$, and place the level in one of the $m$ columns of a one-hot encoding of fixed width (for example $m=256$). There is no dictionary to keep, and new levels are accepted without error. The price: **collisions**, that is, different levels that share a column, and columns that can no longer be interpreted. This is what `FeatureHasher` does in scikit-learn.

#### A tiny example

Eight customers, three cities, and the target "the customer left":

| customer | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| **city** | A | A | A | B | B | B | C | A |
| **left** | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 |

The mean of the target by city is: for A (customers 1, 2, 3, 8), $\frac{1+0+0+0}{4}=0.25$; for B (customers 4, 5, 6), $\frac{1+1+0}{3}\approx0.67$; for C (customer 7 alone), $\frac11=1$. The overall mean is $\frac48=0.5$.

Look at customer 7. They are **alone** in their city, and their encoding is **1, that is, exactly their own label**. The model learns "customers from city C always leave", when it has simply read its own answer back. This is **target leakage**: the encoding of a row was computed **using the target of that very row**. The rarer a level, the more the encoding of its rows resembles their label, and the more misleading the effect.

#### Two remedies

**Smoothing.** We "pull" the mean of a level towards the overall mean $\mu$, all the more strongly as the level is small:

$$\text{encoding}(m)=\frac{n_m\,\bar y_m+k\,\mu}{n_m+k},$$

where $n_m$ is the number of rows in the level, $\bar y_m$ its mean and $k$ a smoothing parameter (a "number of virtual observations" at the mean $\mu$). With $k=2$, city C goes from $1$ to $\frac{1+2\times0.5}{1+2}\approx0.67$: we no longer trust an isolated customer. This formula is a **weighted average** of the local estimate and the global estimate, the same idea as the shrinkage of the mixed models of Volume II (section 1.7).

**Out-of-fold computation.** We cut the training set into $K$ folds. The encoding of the rows of fold $j$ is computed **only with the rows of the other folds**. No row is ever encoded with its own label. The values obtained are noisy, and so much the better: this noise is the one the model will really meet on new data. To encode the test set, we use the means computed on the **whole** training set.

> ⚠️ **The "leave-one-out" trap.** A popular variant removes only the current row from the computation of its level's mean. It looks reasonable, but it leaks **backwards**: within the same city, all the rows whose target is 1 receive a *lower* value than those whose target is 0. A tree then separates the two groups perfectly by reading the encoding. Prefer the computation by folds.

#### What it changes, for real

To measure the effect of the leakage, we need a **high-cardinality** feature: many levels, few rows per level. Our 20 cities have between 141 and 1,788 customers each, which is not "fine" enough for the leakage to show. So we add a fictitious feature, a **zip code with 400 levels drawn at random**, which has *by construction* no link with churn (about 22 customers per code on average in the training set).

```python hide
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from sklearn.model_selection import KFold
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import TargetEncoder

rng = np.random.default_rng(4)
zip_code = pd.Series(rng.integers(0, 400, len(customers)), index=customers.index)      # no link with the target


def naive_encoding(col_tr, y_tr, col_te):
    means = y_tr.groupby(col_tr).mean()
    return col_tr.map(means), col_te.map(means).fillna(y_tr.mean())


def out_of_fold_encoding(col_tr, y_tr, folds=5, seed=0):
    out = pd.Series(index=col_tr.index, dtype=float)
    for i, j in KFold(folds, shuffle=True, random_state=seed).split(col_tr):
        means = y_tr.iloc[i].groupby(col_tr.iloc[i]).mean()
        out.iloc[j] = col_tr.iloc[j].map(means).fillna(y_tr.iloc[i].mean()).values
    return out


a_tr, a_te = naive_encoding(zip_code[tr], ytr, zip_code[te])
o_tr = out_of_fold_encoding(zip_code[tr], ytr)
noise = pd.DataFrame({
    "encoding": ["mean per code, computed on the whole training set", "mean per code, computed out of fold"],
    "training AUC": [roc_auc_score(ytr, a_tr), roc_auc_score(ytr, o_tr)],
    "test AUC": [roc_auc_score(yte, a_te), np.nan],
}).round(3)
print("average number of customers per code (training):", round(len(tr) / 400, 1))
print(noise.to_string(index=False))
```
<!--output-->
```text
average number of customers per code (training): 22.5
                                         encoding  training AUC  test AUC
mean per code, computed on the whole training set         0.678      0.51
              mean per code, computed out of fold         0.509       NaN
```

```python hide-code
print(noise.to_string(index=False, na_rep="(not applicable)"))
```
<!--output-->
```text
                                         encoding  training AUC         test AUC
mean per code, computed on the whole training set         0.678             0.51
              mean per code, computed out of fold         0.509 (not applicable)
```

The result is unambiguous. With the naive encoding, the feature seems to predict churn on the training set (AUC 0.678) although it is **pure noise**: on the test set, the AUC falls to 0.510, that is, to chance level. The out-of-fold computation honestly gives 0.509 from the training stage: it is not fooled. A model trained on the naive version would give importance to a feature that has none.

What about the shop's **real** cities? The next table compares four encodings on the test set. Each number is an AUC, for a logistic regression and for a boosting model.

```python hide
from sklearn.preprocessing import OneHotEncoder

base = customers[NUM].copy()
res = []
modes = {}
modes["without the city"] = (base.loc[tr], base.loc[te])
oh = pd.get_dummies(customers["city"], dtype=float)
modes["one-hot"] = (pd.concat([base, oh], axis=1).loc[tr], pd.concat([base, oh], axis=1).loc[te])
freq = customers["city"].map(customers.loc[tr, "city"].value_counts(normalize=True))
modes["frequency"] = (base.assign(city_freq=freq).loc[tr], base.assign(city_freq=freq).loc[te])
oof = out_of_fold_encoding(customers.loc[tr, "city"], ytr)
_, city_te_test = naive_encoding(customers.loc[tr, "city"], ytr, customers.loc[te, "city"])
modes["target, out of fold"] = (base.loc[tr].assign(city_target=oof), base.loc[te].assign(city_target=city_te_test))
te_sk = TargetEncoder(smooth="auto", cv=5, random_state=0)
city_tr_smooth = te_sk.fit_transform(customers.loc[tr, ["city"]], ytr).ravel()      # fit_transform: out-of-fold computation; fit then transform would leak
modes["target (TargetEncoder, smoothed)"] = (base.loc[tr].assign(city_target=city_tr_smooth),
                                             base.loc[te].assign(city_target=te_sk.transform(customers.loc[te, ["city"]]).ravel()))


def auc_two_models(Xa, Xb):
    lg = make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler(), LogisticRegression(max_iter=3000)).fit(Xa, ytr)
    gb = HistGradientBoostingClassifier(random_state=0, max_iter=100).fit(Xa, ytr)
    return roc_auc_score(yte, lg.predict_proba(Xb)[:, 1]), roc_auc_score(yte, gb.predict_proba(Xb)[:, 1])


rows = []
for name, (Xa, Xb) in modes.items():
    a, b = auc_two_models(Xa, Xb)
    rows.append({"encoding of the city": name, "logistic AUC": a, "boosting AUC": b})
tab_cities = pd.DataFrame(rows).round(3)
print(tab_cities.to_string(index=False))

# uncertainty of an AUC measured on this test set (Hanley and McNeil formula)
n1, n0 = int(yte.sum()), int((1 - yte).sum())
A = 0.87
Q1, Q2 = A / (2 - A), 2 * A * A / (1 + A)
se_auc = np.sqrt((A * (1 - A) + (n1 - 1) * (Q1 - A * A) + (n0 - 1) * (Q2 - A * A)) / (n1 * n0))
print("test set:", n1, "churners and", n0, "others; approximate standard error of an AUC of 0.87:", round(se_auc, 4))
```
<!--output-->
```text
            encoding of the city  logistic AUC  boosting AUC
                without the city         0.858         0.892
                         one-hot         0.863         0.895
                       frequency         0.859         0.897
             target, out of fold         0.864         0.896
target (TargetEncoder, smoothed)         0.864         0.897
test set: 421 churners and 2579 others; approximate standard error of an AUC of 0.87: 0.0114
```

```python hide-code
print(tab_cities.to_string(index=False))
```
<!--output-->
```text
            encoding of the city  logistic AUC  boosting AUC
                without the city         0.858         0.892
                         one-hot         0.863         0.895
                       frequency         0.859         0.897
             target, out of fold         0.864         0.896
target (TargetEncoder, smoothed)         0.864         0.897
```

The five rows look alike: adding the city information improves the AUC by a few thousandths (from 0.858 to 0.864 for the logistic regression, from 0.892 to 0.895–0.897 for boosting), but **the differences between encodings are smaller than the uncertainty** of an AUC measured on 3,000 test customers (a standard error of about 0.011, Hanley and McNeil formula; section 1.4). Do not draw a ranking from them. The lesson is not "this encoding is the best"; it is: **with a few well-populated levels, they all do the job; with many rare levels, only the out-of-fold computation stays honest**.

> ✅ **Key takeaways (encoding).** One-hot for linear models and few levels; ordinal only if the order exists; frequency when you want a single column without the target; **target** for many levels, but **always out of fold and smoothed**. And never with the rows of the test set.

### 4.1.3 Putting the features on the same scale

**Scaling** replaces each feature $x$ with a version whose unit has disappeared. Four transformations dominate.

| Transformation | Formula | Property |
|---|---|---|
| **Standardization** | $\dfrac{x-\bar x}{s}$ | mean 0, standard deviation 1; sensitive to extreme values |
| **Min-max** | $\dfrac{x-x_{\min}}{x_{\max}-x_{\min}}$ | everything in $[0,1]$; one extreme value crushes the others |
| **Robust** | $\dfrac{x-\text{median}}{Q_3-Q_1}$ | uses the median and the interquartile range, **insensitive** to extremes |
| **Quantile** | rank of $x$ in the training set, brought back to $[0,1]$ | uniform distribution; undoes any skewness |

An example worked by hand shows how they differ. Five purchase amounts: \$20, \$25, \$30, \$35 and \$400 (the last one is a large business purchase). The mean is $102$ and the standard deviation $\approx149.1$; the median is $30$ and the interquartile range $35-25=10$.

```python hide
values = np.array([20, 25, 30, 35, 400.0])
mu, sd = values.mean(), values.std()
example = pd.DataFrame({
    "amount": values,
    "standardized": (values - mu) / sd,
    "min-max": (values - values.min()) / (values.max() - values.min()),
    "robust": (values - np.median(values)) / (np.percentile(values, 75) - np.percentile(values, 25)),
    "quantile (rank)": pd.Series(values).rank(method="min").sub(1).div(len(values) - 1).values,
}).round(3)
print("mean", mu, "standard deviation", round(sd, 2))
print(example.to_string(index=False))
```
<!--output-->
```text
mean 102.0 standard deviation 149.08
 amount  standardized  min-max  robust  quantile (rank)
   20.0        -0.550    0.000    -1.0             0.00
   25.0        -0.516    0.013    -0.5             0.25
   30.0        -0.483    0.026     0.0             0.50
   35.0        -0.449    0.039     0.5             0.75
  400.0         1.999    1.000    37.0             1.00
```

```python hide-code
print(example.to_string(index=False))
```
<!--output-->
```text
 amount  standardized  min-max  robust  quantile (rank)
   20.0        -0.550    0.000    -1.0             0.00
   25.0        -0.516    0.013    -0.5             0.25
   30.0        -0.483    0.026     0.0             0.50
   35.0        -0.449    0.039     0.5             0.75
  400.0         1.999    1.000    37.0             1.00
```

The extreme value has two opposite effects. With **standardization** and **min-max**, the four small amounts end up **squeezed** into a tiny range (from $-0.55$ to $-0.45$; from $0$ to $0.04$): the information that tells them apart is crushed. With the **robust** transformation, they keep their spacing ($-1$ to $0.5$) and it is the extreme value that goes very far away ($37$): exactly what we want. The **quantile** transformation spreads everything evenly and no longer cares about the real gaps: it is useful when only the **order** matters.

#### Which model needs what?

Let us measure it on the customers: 12 numerical features, four models, with and without standardization.

```python hide
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import QuantileTransformer, RobustScaler

num12 = ["age", "tenure_months", "orders_12m", "spend_12m", "recency_days", "returns_12m",
         "support_tickets_12m", "loyalty_program", "promos_received_12m", "promo_share",
         "email_open_rate", "area_income"]
Xn = customers[num12]


def score(model, scaler=None, decision=False):
    m = make_pipeline(scaler, model) if scaler is not None else model
    m.fit(Xn.loc[tr], ytr)
    s = m.decision_function(Xn.loc[te]) if decision else m.predict_proba(Xn.loc[te])[:, 1]
    return roc_auc_score(yte, s)


scales = pd.DataFrame({
    "model": ["logistic regression", "k-nearest neighbors (k = 25)", "SVM with a Gaussian kernel", "decision tree (depth 5)"],
    "no scaling": [score(LogisticRegression(max_iter=5000)), score(KNeighborsClassifier(25)),
                   score(SVC(), decision=True), score(DecisionTreeClassifier(max_depth=5, random_state=0))],
    "standardization": [score(LogisticRegression(max_iter=5000), StandardScaler()), score(KNeighborsClassifier(25), StandardScaler()),
                        score(SVC(), StandardScaler(), decision=True), score(DecisionTreeClassifier(max_depth=5, random_state=0), StandardScaler())],
    "quantile": [score(LogisticRegression(max_iter=5000), QuantileTransformer(n_quantiles=200)),
                 score(KNeighborsClassifier(25), QuantileTransformer(n_quantiles=200)),
                 score(SVC(), QuantileTransformer(n_quantiles=200), decision=True),
                 score(DecisionTreeClassifier(max_depth=5, random_state=0), QuantileTransformer(n_quantiles=200))],
}).round(3)
print(scales.to_string(index=False))
raw = LogisticRegression(penalty="l1", solver="liblinear", C=0.01, max_iter=5000).fit(Xn.loc[tr], ytr)
std = LogisticRegression(penalty="l1", solver="liblinear", C=0.01, max_iter=5000).fit(StandardScaler().fit(Xn.loc[tr]).transform(Xn.loc[tr]), ytr)
kept_raw = [n for n, k in zip(num12, raw.coef_[0]) if k != 0]
kept_std = [n for n, k in zip(num12, std.coef_[0]) if k != 0]
print("L1 penalty (C = 0.01), features kept:", len(kept_raw), "without scaling,", len(kept_std), "with")
print("kept only without scaling        :", sorted(set(kept_raw) - set(kept_std)))
print("kept only with standardization   :", sorted(set(kept_std) - set(kept_raw)))
```
<!--output-->
```text
                       model  no scaling  standardization  quantile
         logistic regression       0.856            0.856     0.850
k-nearest neighbors (k = 25)       0.828            0.853     0.838
  SVM with a Gaussian kernel       0.746            0.788     0.781
     decision tree (depth 5)       0.859            0.859     0.859
L1 penalty (C = 0.01), features kept: 8 without scaling, 8 with
kept only without scaling        : ['area_income', 'promos_received_12m']
kept only with standardization   : ['loyalty_program', 'promo_share']
```

```python hide-code
print(scales.to_string(index=False))
print("L1, C = 0.01 -> kept only WITHOUT scaling:", sorted(set(kept_raw) - set(kept_std)))
print("L1, C = 0.01 -> kept only WITH standardization:", sorted(set(kept_std) - set(kept_raw)))
```
<!--output-->
```text
                       model  no scaling  standardization  quantile
         logistic regression       0.856            0.856     0.850
k-nearest neighbors (k = 25)       0.828            0.853     0.838
  SVM with a Gaussian kernel       0.746            0.788     0.781
     decision tree (depth 5)       0.859            0.859     0.859
L1, C = 0.01 -> kept only WITHOUT scaling: ['area_income', 'promos_received_12m']
L1, C = 0.01 -> kept only WITH standardization: ['loyalty_program', 'promo_share']
```

The table confirms the theory. For **k-nearest neighbors**, standardization takes the AUC from 0.828 to 0.853: without it, the amount spent (in hundreds of dollars) crushes everything in the computation of distances. For the **SVM**, the gain is from 0.746 to 0.788. The **tree** does not move (0.859 in every case): the thresholds change value, not meaning. As for the **logistic regression**, its AUC does not change here (0.856), because the solution of a model without a penalty does not depend on the units of the features: if we multiply a feature by 1,000, its coefficient is divided by 1,000 and the predictions stay the same (scikit-learn applies a light penalty by default, negligible here with 9,000 customers). Things are different as soon as we **penalize** the coefficients (regularization, Volume II, section 1.5, and chapter 2, section 2.1.5): a penalty counts coefficients, and a coefficient depends on the unit of its feature. The last two lines of the output show the effect on a strong $\ell_1$ penalty (which sets the least useful features to zero): without scaling, it **discards** `loyalty_program` and `promo_share` (small-scale features, 0/1 and 0 to 1, which need large coefficients to carry any weight) and keeps `area_income` and `promos_received_12m`; with standardization, the selection is reversed. The AUC hardly moves, but **the model is no longer the same**: without scaling, the unit decides what is "important".

> 💡 **Rule of thumb.** Standardize for anything that computes distances or penalizes coefficients (kNN, SVM, regularized regression, neural networks, PCA). Do not worry about it for trees, forests and boosting. If there are marked extreme values, prefer the robust version.

### 4.1.4 Correcting skewness: logarithm, Box-Cox, Yeo-Johnson

Amounts, durations and counts are almost always **right-skewed**: many small values, a few very large ones (this is the situation of order values, seen in Volume I, section 3.1.3). A **concave** transformation (the logarithm, the square root) pulls in the right tail and makes the distribution more symmetric. The **Box-Cox** family generalizes this idea with a parameter $\lambda$ chosen from the data:

$$x\mapsto\begin{cases}\dfrac{x^{\lambda}-1}{\lambda}&\lambda\neq0\\[2mm]\ln x&\lambda=0\end{cases}\qquad(x>0).$$

For $\lambda=1$, nothing changes (up to a shift); for $\lambda=0$, it is the logarithm; for $\lambda=\frac12$, a square root. Box-Cox requires **strictly positive** values. The **Yeo-Johnson** version also accepts zero and negative values, by treating each sign separately:

$$x\mapsto\begin{cases}\dfrac{(x+1)^{\lambda}-1}{\lambda}&x\ge0,\ \lambda\neq0\\[1mm]\ln(x+1)&x\ge0,\ \lambda=0\\[1mm]-\dfrac{(1-x)^{2-\lambda}-1}{2-\lambda}&x<0,\ \lambda\neq2\end{cases}$$

(the case $x<0,\ \lambda=2$ is $-\ln(1-x)$). The parameter $\lambda$ is chosen by maximum likelihood, **on the training set**.

```python hide
from sklearn.preprocessing import PowerTransformer

skewed_cols = ["spend_12m", "orders_12m", "recency_days", "average_order"]
Z = customers[skewed_cols].dropna()
pt = PowerTransformer(method="yeo-johnson").fit(Z)
skewness = pd.DataFrame({
    "raw": Z.skew(),
    "after log(1 + x)": np.log1p(Z).skew(),
    "after Yeo-Johnson": pd.DataFrame(pt.transform(Z), columns=skewed_cols).skew(),
}).round(2)
lambdas = dict(zip(skewed_cols, pt.lambdas_.round(2)))
print(skewness.to_string())
print("Yeo-Johnson lambda parameters:", lambdas)

fig, ax = plt.subplots(1, 3, figsize=(11, 3.2), sharey=False)
v = Z["spend_12m"]
for a, (title, data, color) in zip(ax, [("Raw", v, BLUE), ("log(1 + x)", np.log1p(v), ORANGE),
                                        ("Yeo-Johnson", pd.Series(pt.transform(Z)[:, 0]), AQUA)]):
    a.hist(data, bins=45, color=color, alpha=0.9)
    a.set_title(title)
    a.set_xlabel("spend over the last 12 months")
ax[0].set_ylabel("number of customers")
plt.tight_layout()
plt.savefig("figures/ch04-skewness.png", dpi=200, bbox_inches="tight")
plt.close()

Xlog = customers[NUM].copy()
for col in ["spend_12m", "orders_12m", "recency_days", "average_order", "returns_12m", "support_tickets_12m", "promos_received_12m"]:
    Xlog[col] = np.log1p(Xlog[col])
print("logistic: raw features", auc_logit(customers[NUM]), "| features in log(1 + x)", auc_logit(Xlog))
```
<!--output-->
```text
                raw  after log(1 + x)  after Yeo-Johnson
spend_12m      2.88              0.06               0.00
orders_12m     1.71              0.35               0.06
recency_days   1.89             -0.48              -0.03
average_order  2.54              0.75              -0.00
Yeo-Johnson lambda parameters: {'spend_12m': np.float64(-0.03), 'orders_12m': np.float64(-0.29), 'recency_days': np.float64(0.15), 'average_order': np.float64(-0.47)}
logistic: raw features 0.858 | features in log(1 + x) 0.852
```

```python hide-code
print(skewness.to_string())
```
<!--output-->
```text
                raw  after log(1 + x)  after Yeo-Johnson
spend_12m      2.88              0.06               0.00
orders_12m     1.71              0.35               0.06
recency_days   1.89             -0.48              -0.03
average_order  2.54              0.75              -0.00
```

![Distribution of the amount spent over 12 months (customers who placed an order): raw, after the logarithm, after the Yeo-Johnson transformation.](figures/ch04-skewness.png)

The skewness coefficient (Volume I, section 3.1) of the amount spent goes from 2.88 to 0.06 with the logarithm, and to 0.00 with Yeo-Johnson: the distribution becomes almost symmetric. But does a transformation that makes prettier histograms **improve the model**? Here, no: the logistic regression on the raw features gets an AUC of 0.858, and 0.852 after taking logarithms. Whether a customer leaves depends on features such as recency *in days*, with thresholds that make sense in that unit; squashing them does not help. **A transformation is an assumption about the shape of the relationship with the target**, not a neutral cleaning step.

> ⚠️ **Normalizing is not always useful.** We transform for a given model and for a specific reason (a linear regression sensitive to extremes, an SVM, a readable chart), not by reflex. Tree-based models gain nothing from it. And you must **always** measure on a validation set.

**Cutting into classes** (*binning*) is another way to break free from the shape: we replace a continuous feature with classes ("less than 30 days", "30 to 60 days"…), which are then one-hot encoded. This lets a linear model represent a relationship that is not monotonic or that has thresholds, but at the price of losing information inside the classes, and of having to choose boundaries. In 4.2 we will see a better way to find useful boundaries from the data.

### 4.1.5 Missing values

A missing value is not a technical detail: it **tells a story** about how the data were produced. We distinguish three mechanisms (Volume II, introduction: assumptions get checked).

- **MCAR** (*missing completely at random*): being missing depends on nothing. A sensor breaks down at random. Dropping the rows does not introduce bias; imputing with the mean does not bias the mean, but it reduces the spread.
- **MAR** (*missing at random*): being missing depends on other, **observed** variables. Customers with no recorded device are more often those who came to the shop. We can correct for it by relying on these variables.
- **MNAR** (*missing not at random*): being missing depends on the **missing value itself**. Unhappy customers answer the satisfaction survey less often. We cannot fully correct for it with the observed data alone.

Our customers have four incomplete features, of different kinds.

```python hide
missing = []
for col, kind in [("average_order", "structural: no order, so no order value"),
                  ("average_satisfaction", "probably MNAR: less satisfied customers answer less often"),
                  ("device", "random (MCAR): device not recorded"),
                  ("average_delivery_days", "random (MCAR): delivery not filled in")]:
    m = customers[col].isna()
    missing.append({"feature": col, "share missing": m.mean(), "churn if missing": y[m].mean(),
                    "churn if present": y[~m].mean(), "kind": kind})
tab_missing = pd.DataFrame(missing).round(3)
no_order = (customers["orders_12m"] == 0)
print(tab_missing.drop(columns="kind").to_string(index=False))
print("order value missing exactly when there is no order:", bool((customers["average_order"].isna() == no_order).all()))
print("share of customers with no missing value (14 numerical features):", round(customers[NUM].notna().all(axis=1).mean(), 3))
```
<!--output-->
```text
              feature  share missing  churn if missing  churn if present
        average_order          0.136             0.420             0.096
 average_satisfaction          0.128             0.115             0.144
               device          0.152             0.154             0.138
average_delivery_days          0.120             0.135             0.141
order value missing exactly when there is no order: True
share of customers with no missing value (14 numerical features): 0.664
```

```python hide-code
print(tab_missing.drop(columns="kind").to_string(index=False))
```
<!--output-->
```text
              feature  share missing  churn if missing  churn if present
        average_order          0.136             0.420             0.096
 average_satisfaction          0.128             0.115             0.144
               device          0.152             0.154             0.138
average_delivery_days          0.120             0.135             0.141
```

The figures show that **the very fact of being missing is sometimes very informative**. A missing order value means "no order in 12 months", and these customers leave in **42%** of cases against 9.6% for the others. A missing satisfaction score, on the other hand, goes with a lower churn rate (11.5% against 14.4%). The other two features (device, delivery) have no clear link with churn, as expected when values go missing at random.

#### What should we do?

- **Drop the incomplete rows**: simple, but in this dataset only 66% of the rows are complete; we throw away a third of the customers, and we bias the sample as soon as being missing is informative.
- **Impute** a value: the mean, the median, a constant, the value of the nearest neighbors, or a prediction by another model (iterative imputation).
- **Add a missingness indicator**: a 0/1 column, "this value was missing", next to the imputed value. The model can then use the absence as information.
- **Let the model deal with it**: some boosting libraries (`HistGradientBoosting`, XGBoost, LightGBM) handle missing values natively by learning, at each threshold, which side to send them to.

Let us compare them on our data.

```python hide
from sklearn.experimental import enable_iterative_imputer
from sklearn.impute import KNNImputer, IterativeImputer

Xm = customers[NUM]
strategies = [("mean", SimpleImputer(strategy="mean")), ("median", SimpleImputer(strategy="median")),
              ("median + missingness indicators", SimpleImputer(strategy="median", add_indicator=True)),
              ("constant 0 + missingness indicators", SimpleImputer(strategy="constant", fill_value=0, add_indicator=True)),
              ("nearest neighbors (k = 5)", KNNImputer(n_neighbors=5)),
              ("iterative imputation", IterativeImputer(random_state=0, max_iter=5))]
rows = []
for name, imp in strategies:
    A, B = imp.fit_transform(Xm.loc[tr]), imp.transform(Xm.loc[te])
    sc = StandardScaler().fit(A)
    lg = LogisticRegression(max_iter=3000).fit(sc.transform(A), ytr)
    gb = HistGradientBoostingClassifier(random_state=0, max_iter=100).fit(A, ytr)
    rows.append({"strategy": name, "logistic AUC": roc_auc_score(yte, lg.predict_proba(sc.transform(B))[:, 1]),
                 "boosting AUC": roc_auc_score(yte, gb.predict_proba(B)[:, 1])})
gb_nat = HistGradientBoostingClassifier(random_state=0, max_iter=100).fit(Xm.loc[tr], ytr)
rows.append({"strategy": "boosting: native handling (no imputation)", "logistic AUC": np.nan,
             "boosting AUC": roc_auc_score(yte, gb_nat.predict_proba(Xm.loc[te])[:, 1])})
tab_impute = pd.DataFrame(rows).round(3)
print(tab_impute.to_string(index=False, na_rep="-"))
```
<!--output-->
```text
                                 strategy  logistic AUC  boosting AUC
                                     mean         0.859         0.894
                                   median         0.859         0.896
          median + missingness indicators         0.858         0.896
      constant 0 + missingness indicators         0.858         0.894
                nearest neighbors (k = 5)         0.859         0.894
                     iterative imputation         0.859         0.894
boosting: native handling (no imputation)             -         0.892
```

```python hide-code
print(tab_impute.to_string(index=False, na_rep="-"))
```
<!--output-->
```text
                                 strategy  logistic AUC  boosting AUC
                                     mean         0.859         0.894
                                   median         0.859         0.896
          median + missingness indicators         0.858         0.896
      constant 0 + missingness indicators         0.858         0.894
                nearest neighbors (k = 5)         0.859         0.894
                     iterative imputation         0.859         0.894
boosting: native handling (no imputation)             -         0.892
```

The seven rows give **practically the same result**: from 0.858 to 0.859 for the logistic regression, from 0.892 to 0.896 for boosting. In these data, the choice of imputation hardly matters at all, first because the features that really count (recency, number of orders) are complete, and second because the information "no order" is already carried by an observed feature. That is reassuring, but **not universal**: the next small example shows a case where the missingness indicator changes everything.

#### When being missing is the information

Let us simulate 6,000 customers with a feature $x$ linked to the target ($y=1$ if the customer leaves), and make $x$ missing **more often when the customer leaves**: an MNAR mechanism, like a customer who asked to cancel and was no longer measured.

```python hide
rng = np.random.default_rng(11)
n = 6000
x = rng.normal(size=n)
yy = rng.binomial(1, 1 / (1 + np.exp(-(-1.5 + 0.8 * x))))
is_missing = rng.random(n) < np.where(yy == 1, 0.55, 0.10)                  # missing much more often when yy = 1
xobs = np.where(is_missing, np.nan, x)
Xd = pd.DataFrame({"x": xobs})
a_tr, a_te, b_tr, b_te = train_test_split(Xd, yy, test_size=0.3, random_state=0, stratify=yy)


def auc_impute(add_ind):
    m = make_pipeline(SimpleImputer(strategy="mean", add_indicator=add_ind), LogisticRegression())
    m.fit(a_tr, b_tr)
    return roc_auc_score(b_te, m.predict_proba(a_te)[:, 1])


mn = pd.DataFrame({"treatment": ["mean imputation alone", "mean + missingness indicator"],
                   "AUC": [auc_impute(False), auc_impute(True)]}).round(3)
print("share missing among churners", round(is_missing[yy == 1].mean(), 3), "| among the others", round(is_missing[yy == 0].mean(), 3))
print(mn.to_string(index=False))
```
<!--output-->
```text
share missing among churners 0.535 | among the others 0.094
                   treatment   AUC
       mean imputation alone 0.610
mean + missingness indicator 0.819
```

```python hide-code
print(mn.to_string(index=False))
```
<!--output-->
```text
                   treatment   AUC
       mean imputation alone 0.610
mean + missingness indicator 0.819
```

In this simulation, the value is missing for 53.5% of the churners against 9.4% of the others. When being missing is informative, imputation alone throws this information away: the AUC stays modest (0.610). With the indicator, the model learns that "missing" means "probably gone", and the AUC climbs to 0.819. Hence a simple rule: **always add a missingness indicator for the features whose absence you suspect to be informative**, and let the model decide.

> ⚠️ **Imputing before splitting is a leak.** The mean, the median or the neighbors used to fill the gaps must be computed on the training set and **then applied** to the test set. Imputing the whole table before the split lets information from the test set into the training. The leak is small for a mean over 12,000 rows; it becomes serious with small samples or model-based imputation.

> ✅ **Key takeaways (missing values).** First understand *why* it is missing (structural, random, informative). Dropping rows is the last resort. Impute with the median, **add an indicator** when being missing may mean something, or let a boosting model handle the gaps. And impute **inside** the cross-validation.

### 4.1.6 Putting it all together, without leakage: `Pipeline` and `ColumnTransformer`

We have met four operations that **learn something from the data**: target encoding (means), standardization (a mean and a standard deviation), imputation (a median), the power transformation (a $\lambda$). For each of them, the rule is the same: learn it on the training set (or, in a cross-validation, on the training folds only), then apply it to the rest.

Doing this by hand, fold after fold, is a recipe for forgetting something. Libraries provide objects that **enforce** it:

- a **`Pipeline`** chains steps (preprocessing, then model) and behaves like a single model: `fit` learns all the steps on the data it is given, `predict` applies them;
- a **`ColumnTransformer`** applies different treatments to groups of columns (numerical on one side, categorical on the other).

Passed to `cross_val_score`, a pipeline redoes **at each fold** the complete learning of the preprocessing on the training folds: no leak is possible any more, not even by clumsiness.

```python
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score

numerical = make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler())
categorical = make_pipeline(SimpleImputer(strategy="most_frequent"), OneHotEncoder(handle_unknown="ignore"))
prep = ColumnTransformer([("num", numerical, NUM),
                          ("cat", categorical, ["city", "acquisition_channel", "device", "preferred_category"])])
model = make_pipeline(prep, LogisticRegression(max_iter=3000))
scores = cross_val_score(model, customers.loc[tr], ytr, cv=5, scoring="roc_auc")
print(f"Cross-validated AUC: {scores.mean():.3f} (± {scores.std():.3f})")
```
<!--output-->
```text
Cross-validated AUC: 0.860 (± 0.013)
```

This assembly is the **complete model**: the fourteen numerical features are imputed (with indicators) then standardized, the four categorical features are imputed then one-hot encoded (`handle_unknown="ignore"` avoids an error if a level was not seen in training), and then the logistic regression is fitted. The cross-validation runs on the training set (the test set remains untouchable, chapter 1, section 1.4.4) and gives an AUC of 0.860, with a standard deviation of 0.013 from one fold to another. Once fitted on the whole training set, the pipeline gets 0.866 on the test set, consistent with the cross-validation and slightly better than the logistic regression on the numerical features alone (0.858), thanks to the four categorical features.

> 💡 **A single object to save.** Once fitted on the whole training set, the pipeline contains **everything**: preprocessing and model. To predict on new customers, you hand it the raw table. There is no way to forget a step, or to apply in production a preprocessing that differs from the one used in training.

```python hide
full_model = make_pipeline(prep, LogisticRegression(max_iter=3000)).fit(customers.loc[tr], ytr)
auc_pipeline = roc_auc_score(yte, full_model.predict_proba(customers.loc[te])[:, 1])
print("Test AUC of the complete logistic pipeline:", round(auc_pipeline, 3))
```
<!--output-->
```text
Test AUC of the complete logistic pipeline: 0.866
```

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 (a complete pipeline step by step), 4.2 (out-of-fold target encoding, written by hand) and 4.3 (comparing strategies for missing values); exercises 4.1 to 4.5.
