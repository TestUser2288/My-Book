# Chapter 4: Feature Engineering and Imbalanced Data

> "Algorithms do not see your data: they see the numbers you give them."

The previous chapters dealt with the **model**: how to evaluate it (chapter 1), which families to choose from (chapter 2). This chapter looks at what happens **before** the model: the way we **present** the data to the algorithm. The same model, on the same customers, can go from a mediocre result to a very good one depending on how a city is encoded, how a missing value is replaced, or how a rule of common sense is turned into a feature. And it can be spectacularly wrong, while displaying 99% accuracy, when what it has to detect is rare.

## The path of this chapter

- **4.1 Encoding, scaling, transformations**: turn categories, units and missing values into numbers that models can read, **without data leakage**; put everything together in a `Pipeline`.
- **4.2 Creating and selecting features**: build features that express what we know about the business, discover thresholds from the data, spot redundancy and leakage.
- **4.3 Imbalanced classes**: why accuracy misleads, what class weights and resampling really do, and the decisive role of the **decision threshold** and of **costs**.
- ➕ **4.4 Feature selection methods**: filter, wrapper, embedded methods, and the trap of selection bias.
- ➕ **4.5 SMOTE and its variants**: making synthetic examples, and above all knowing when not to.
- **Chapter summary**.

> 🧭 **The common thread of the chapter: the order of operations.** Almost all the serious mistakes of this chapter have the same shape: an operation that *learns something from the data* (a mean, a most frequent category, a threshold, a synthetic sample) is applied **before** the split between training and validation. The validation set then "knows" things about itself, and the performance on display is too good to be true. Remember the rule; we will meet it six times: **everything that is learned is learned on the training set, and only there** (chapter 1, section 1.1).

## The data of the chapter

Two of the shop's files serve as examples (both **simulated**; see the introduction of the volume).

| File | Content | Target | Used for |
|---|---|---|---|
| `customers_ml.csv` | 12,000 customers observed on December 31, 2025: age, city (20 levels), acquisition channel, activity over the last 12 months, satisfaction, support, promotions… | `churn_90d`: the customer places no order in the following 90 days (14% of customers) | encoding, scales, missing values, creating features, selection |
| `transactions.csv` | 60,000 online orders: amount, hour, device, distance between addresses, age of the account… | `fraud`: the order is fraudulent (0.8% of orders) | imbalanced classes, SMOTE |


The training/test split (75% / 25%, stratified on the target, fixed seed) is the same throughout the chapter; it is made **once and for all, before** any learning. On the raw numerical features, a logistic regression reaches an AUC of 0.858 on the test set and gradient boosting 0.892: these are our **starting points**. The sections that follow show what the different ways of preparing the features are worth, or are not worth.

> 📒 **Practice.** Workbook, chapter 4: the workbook chapter opens with a "Setup" section that loads these data and makes this split again.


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


```text
                                         encoding  training AUC         test AUC
mean per code, computed on the whole training set         0.678             0.51
              mean per code, computed out of fold         0.509 (not applicable)
```

The result is unambiguous. With the naive encoding, the feature seems to predict churn on the training set (AUC 0.678) although it is **pure noise**: on the test set, the AUC falls to 0.510, that is, to chance level. The out-of-fold computation honestly gives 0.509 from the training stage: it is not fooled. A model trained on the naive version would give importance to a feature that has none.

What about the shop's **real** cities? The next table compares four encodings on the test set. Each number is an AUC, for a logistic regression and for a boosting model.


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


> 📒 **Practice.** Workbook, chapter 4: applications 4.1 (a complete pipeline step by step), 4.2 (out-of-fold target encoding, written by hand) and 4.3 (comparing strategies for missing values); exercises 4.1 to 4.5.


## 4.2 Creating and selecting features

The previous section taught us how to **present** the features we already have. This one teaches us how to **build** new ones and decide which to keep. This is often where most of the performance is won: a model knows how to combine features, but it does not always guess the **notions** that you know from the business ("a customer who no longer comes back", "a promotion that attracts bargain hunters").

### 4.2.1 Thinking like the business: features that mean something

A new feature is a **calculation on the existing columns** that expresses an idea. The most useful families are the following.

**Ratios and rates.** A raw count can rarely be compared from one customer to another: 3 returns is a lot for 4 orders, very little for 40. The **return rate** (returns divided by orders) and the **support tickets per order**, on the other hand, can be compared. A **monthly frequency** (orders divided by tenure, capped at 12 months) corrects the "recent customer" effect.

**RFM profiles.** In retail, three quantities sum up a customer: **recency** (how long ago did they order?), **frequency** (how many times?) and **monetary value** (how much did they spend?). Our data already contain them; we combine them to bring out profiles ("big but dormant", "small but regular").

**Situation indicators.** A 0/1 that encodes a business fact: *never ordered*, *inactive for more than five months*, *contacted support at least three times*. They make explicit the **thresholds** that linear models cannot learn on their own.

**Interactions.** The product or the combination of two features: a customer who is dissatisfied **and** inactive is far more at risk than the sum of the two risks. A linear model only sees *additive* effects; the interaction has to be given to it.

**Time components.** A date breaks down into day of the week, month, hour, time elapsed since an event. An hour raises a particular problem, treated further on (4.2.4).

> 💡 **Where do ideas come from?** (1) Ask the people who know the business: *what makes a customer leave?* (2) Look at the mistakes of the baseline model: which customers does it get wrong, and what do they have in common? (3) Look at trees: their first questions suggest useful thresholds (4.2.2). A created feature is a **hypothesis**; it is tested on the validation data.

### 4.2.2 Discovering thresholds from the data

In which range of recency does the risk of churn take off? Rather than guess, let us look at the churn rate observed **on the training set** (never on the test set: choosing a threshold by looking at the test would be a leak), crossing recency with satisfaction.


![Churn rate (in %) by recency, split by satisfaction: the risk is moderate up to about 160 days, then explodes, especially among dissatisfied customers.](figures/ch04-recency-thresholds.png)

Two facts stand out. The risk of churn is **low and almost flat** up to 120 days of recency (from 5.9% to 9.3%), then it **rises**: 12.9% between 121 and 160 days, 28.4% between 161 and 200, 36.5% beyond that. And the rise is **much steeper when satisfaction is low**: between 161 and 200 days, the churn rate reaches **67%** among dissatisfied customers (below 3.15) against **15%** among the others. The same number of days without an order does not mean the same thing for a happy customer and for an unhappy one. This is an **interaction with a threshold**, exactly what a linear model cannot represent with the raw features.

To find the thresholds precisely, we can let a **shallow tree** suggest them. Its first questions are, by construction, those that best separate the churners from the others.


```text
thresholds suggested by the tree of depth 3 (training only):
  recency_days <= 160.5
  age <= 20.5
  promo_share <= 0.6
  average_satisfaction <= 3.15
  age <= 28.5
```

The tree puts **recency around 160 days** at the top, then, in the branch of inactive customers, **satisfaction around 3.15**; it also isolates a threshold of **promotion share close to 0.60** and two age thresholds that single out the youngest customers (20 or younger among active customers, 28 or younger among the inactive ones who are not dissatisfied). These values are **candidates**: we turn them into features and measure whether they help.

### 4.2.3 Build, then measure

A rule indicator is written in one line:

```python
inactive_and_unhappy = ((customers["recency_days"] > 160) & (customers["average_satisfaction"] < 3.15)).astype(int)
print("share of customers concerned:", round(inactive_and_unhappy.mean(), 3))
```
<!--output-->
```text
share of customers concerned: 0.062
```

Let us build an enriched set of features, in three stages: the raw features, then **generic** features (ratios, frequencies, logs), then **rule indicators** built with the thresholds discovered in the previous step.


```text
           mean         size      
returns   False  True  False True 
tickets3                          
False     0.139  0.098  7591  1099
True      0.303  0.615   284    26

            features  number of columns  logistic AUC  boosting AUC
     14 raw features                 14         0.858         0.892
+ 6 generic features                 20         0.871         0.893
 + 3 rule indicators                 23         0.900         0.900
```

The third rule comes from a cross table computed on the training set: among the 26 customers who combine at least three support tickets with more than 20% of returns, **61.5%** leave, against 13.9% of the customers who have neither (and 30.3% of those who only have the tickets). The group is small, but the gap is clear.

The table has a lot to teach.

- The **generic features** earn the logistic regression 0.013 of AUC (from 0.858 to 0.871) and change almost nothing for boosting (0.892 then 0.893).
- The **rule indicators**, on the other hand, take the logistic regression to **0.900**: a gain of 0.042 over the raw features, which puts it **level with boosting** (0.900), even though logistic regression remains a simple, fast and interpretable model. Boosting, which already discovered these thresholds and interactions on its own, gains little (0.008), less than the uncertainty of an AUC on 3,000 customers (about 0.011, section 4.1).

> 💡 **Feature engineering and model choice are two ways to get the same thing.** A flexible model (trees, boosting) learns thresholds and interactions by itself; a simple model needs to be **given** them. When both reach the same level, the simple model often wins on readability. Conversely, do not expect the same features to help a boosting model.

> ⚠️ **Thresholds discovered on the training set, evaluated on the test set.** The thresholds (160 days, 3.15, 0.60, as well as "at least 3 tickets and more than 20% of returns") were read on the training set. Had we chosen them by looking at the test set, the gain on display would have been inflated: this is the discreet form of data leakage. Business rules known in advance do not raise this problem; those found in the data do.

### 4.2.4 Cyclical features: the example of the hour

An order placed at 11 p.m. and another at 1 a.m. are **close** in the day, but their values (23 and 1) are **far apart** on the number line. For a linear model or a distance, the hour as an integer is misleading: the "end" of the day is glued to its "beginning". The solution is to place the hour on a **circle**, by replacing it with two coordinates:

$$\text{hour}\ \mapsto\ \Bigl(\sin\frac{2\pi\,h}{24},\ \cos\frac{2\pi\,h}{24}\Bigr).$$

Midnight and 11 p.m. become two neighboring points on the circle, while midnight and noon are opposite points. The same idea applies to the day of the week (period 7) and to the month (period 12).

Let us see its effect on the frauds of `transactions.csv`, which are concentrated at night.


```text
        encoding of the hour   AUC  average precision (PR-AUC)
hour as an integer (0 to 23) 0.920                       0.254
     hour as sine and cosine 0.928                       0.262
 "night" indicator (23 to 4) 0.935                       0.284
```

On the training set, 4.1% of the orders placed between 11 p.m. and 4 a.m. (hours 23 to 4) are fraudulent, against 0.6% the rest of the time: the concentration at night can be read directly in the hourly rates. The encoding of the hour matters, but **modestly**: the AUC goes from 0.920 (hour as an integer) to 0.928 (sine and cosine) then 0.935 ("night" indicator), and the average precision from 0.254 to 0.262 then 0.284. The differences agree with the theory, but with 146 test frauds they remain fragile (4.3.6). The indicator is the most economical and the most telling, **provided you know the useful zone** (here, read on the training set); the sine/cosine pair is the general choice when you do not know in advance where it lies.

### 4.2.5 Aggregating: from several rows to one row per customer

Many datasets contain **several rows per entity**: all the orders of a customer, all the runs of a machine. The model expects **one row per customer**. So we **aggregate**, with functions that summarize each entity: the number of orders, the total, mean and maximum amount, the standard deviation, the date of the last order, the share of orders on promotion… The features `orders_12m`, `spend_12m`, `average_order` and `recency_days` of our customer file are precisely aggregates of an order history.

An example worked by hand: a customer placed four orders of \$30, \$45, \$45 and \$120, the last one 12 days ago. Their aggregated features are: count $=4$, total $=240$, mean $=60$, maximum $=120$, median $=45$, recency $=12$ days. Each aggregate is a **hypothesis about what matters**: the mean hides an isolated large purchase, the maximum reveals it.

> ⚠️ **Aggregating over time means choosing a date.** The aggregates of a customer must only use orders placed **before the prediction date**. Including an order placed after the reference date is a data leak, the most common one in practice (see below).

### 4.2.6 Redundancy, zero variance and leakage

Before feeding the model, three common-sense checks.

**Nearly constant features** bring nothing (a column in which 99.9% of the values are equal). We drop them without regret.

**Redundant features** carry the same information: `spend_12m` is roughly the number of orders multiplied by the average order value, and the share of purchases on promotion is linked to the number of promotions received. They do not harm a tree, but they make the coefficients of a linear model unstable (Volume II, section 1.3, multicollinearity).


```text
orders_12m           spend_12m        0.74
promos_received_12m  promo_share      0.67
spend_12m            average_order    0.50
orders_12m           returns_12m      0.49
```

**Data leakage** is the most important check. Our file deliberately contains a trap feature, `orders_after_target`, which counts the orders of the **following three months**. It belongs to the future: we do not know it at prediction time. How can we spot it?


```text
            feature  AUC alone
          spend_12m      0.780
orders_after_target      0.760
         orders_12m      0.752
       recency_days      0.740
                age      0.717
```

The first idea is to look at the **quality of each feature taken alone** (univariate AUC). It fails here: the leaking feature reaches 0.760, **less** than the spend of the last 12 months (0.780), a perfectly legitimate feature. This leak is **insidious** because it is noisy: a number of future orders is random, and only the customers who will never come back systematically have zero. On the other hand, it **adds** information that the other features do not have: with it, boosting goes from 0.892 to 0.928, a gain of 0.036 that no business idea can explain.

So no automatic test replaces the **common-sense question** to ask of every feature: *on what date is this value known, compared with the date on which I want to predict?* For `orders_after_target`, the answer is "three months **later**", and the feature is excluded. The other warning signs are a gain that is "too good" after adding a single feature, an outsized importance for a feature whose name suggests an **outcome** ("after", "cancellation", "final balance"), and a performance that **collapses** in production (chapter 1, section 1.1). A feature that makes the model much better than the business would lead you to hope is suspicious before it is precious.

> ✅ **Key takeaways (creating and selecting).** Build features that express business ideas (ratios, rates, situation indicators, interactions); find thresholds on the training set; give a simple model what a flexible model discovers on its own. Encode cyclical features on a circle. Drop constant and redundant features, and **hunt down leakage**: a feature that is too good to be true is suspicious.

> 📒 **Practice.** Workbook, chapter 4: application 4.4 (creating RFM features and measuring what they bring), exercises 4.6 to 4.8.


## 4.3 Imbalanced classes: weighting and resampling

One fraudulent order in 120, one customer in seven who leaves, one machine failure in a thousand: the events that interest us most are almost always **rare**. Models, however, are built to minimize an **average** error over the data: when 99% of the rows belong to one class, they mostly learn to handle that one well. This section explains why the usual metric (accuracy) becomes misleading, what the remedies really do (weights, resampling), and why the **decision threshold** is often the most powerful and the most neglected lever.

### 4.3.1 Why accuracy misleads

Our file `transactions.csv` contains 60,000 online orders, 0.8% of which are frauds. After the usual split (70% for training, 30% for the test, stratified), the test set has 18,000 orders, 146 of them fraudulent.

Consider the **laziest possible model**: it answers "not a fraud" for every order. It is wrong on the 146 frauds and right on all the others, which gives an **accuracy** (share of correct answers) of $\frac{17{,}854}{18{,}000}\approx99.19\%$. A score that looks excellent, for a model that detects **no** fraud at all.


The confusion matrix makes the illusion visible. It crosses reality (in rows) with the decision of the model (in columns):

| | decision "not a fraud" | decision "fraud" |
|---|---|---|
| **really not a fraud** | true negatives (TN): 17,854 | false positives (FP): 0 |
| **really a fraud** | **false negatives (FN): 146** | true positives (TP): 0 |

Two measures describe better what matters when the rare class is the one we care about (they are detailed in 5.1). **Precision** answers "among the alerts, what share is right?", and **recall** answers "among the frauds, what share is detected?":

$$\text{precision}=\frac{\text{TP}}{\text{TP}+\text{FP}},\qquad \text{recall}=\frac{\text{TP}}{\text{TP}+\text{FN}}.$$

The lazy model has a recall of **0%**; its 99.19% accuracy says nothing about it. Hence an absolute rule: **with imbalanced classes, never judge on accuracy.**

#### Even the AUC can be falsely reassuring

Let us train a logistic regression on these data and measure two ranking scores. The **ROC-AUC** (Volume II, section 2.2) compares the rates of true and false positives at all thresholds. The **average precision** (PR-AUC, area under the precision-recall curve) measures instead the quality of the top of the ranking, where the alerts are.


The ROC-AUC is 0.921: the model ranks very well. But the PR-AUC is only 0.260 (a random ranking would give 0.008), and at a threshold of 0.5 the logistic regression detects only **10% of the frauds** (recall 0.103): out of 146 frauds, it finds 15 and lets 131 through. The ROC-AUC is **optimistic** when the positive class is rare: the 17,854 negatives weigh so much in the false positive rates that a small error on them looks negligible. The PR-AUC, which ignores the true negatives, is stricter and more informative.

> ✅ **Key takeaways.** Accuracy: to be avoided. ROC-AUC: informative but lenient. **PR-AUC, precision and recall**: the right tools when the rare class is the point. (Details and other metrics: section 5.1.)

### 4.3.2 Class weighting

The first idea is to **tell the model that the rare class counts more**. The loss of a logistic regression is the average log loss (Volume II, section 2.2):

$$L(\boldsymbol\beta)=-\frac1n\sum_{i=1}^n\Bigl[y_i\ln p_i+(1-y_i)\ln(1-p_i)\Bigr].$$

We **weight** it: an error on an example of class 1 costs $w$ times more than an error on an example of class 0.

$$L_w(\boldsymbol\beta)=-\frac1n\sum_{i=1}^n\Bigl[w\,y_i\ln p_i+(1-y_i)\ln(1-p_i)\Bigr].$$

This is equivalent to **copying each positive example $w$ times**. The option `class_weight="balanced"` chooses $w$ so that the two classes weigh the same in total, that is, $w=\frac{n_0}{n_1}$ (here $w\approx122.5$). In scikit-learn, it is a simple parameter of the model:

```python
from sklearn.linear_model import LogisticRegression

weighted_model = LogisticRegression(class_weight="balanced", max_iter=3000)      # w = n0 / n1 for the rare class
# you can also give the weights by hand: class_weight={0: 1, 1: 20}
```

#### What it changes, exactly

Consider the simplest case, with no input feature at all: a constant probability $p$ for everyone. If the proportion of positives is $\pi$, the average weighted loss is $-[\,w\pi\ln p+(1-\pi)\ln(1-p)\,]$. Differentiating with respect to $p$ and setting the derivative to zero,

$$\frac{w\pi}{p}-\frac{1-\pi}{1-p}=0\quad\Longrightarrow\quad\frac{p^\star}{1-p^\star}=w\,\frac{\pi}{1-\pi}.$$

The estimated probability therefore has its **odds multiplied by $w$**: the weighting has not made the model "smarter", it has **shifted its probabilities upwards**. For a well-specified logistic regression with several features, the same reasoning says that only the constant term changes, by $\ln w$, and that the other coefficients (hence the **ranking** of the orders) do not move. Let us check.


```text
weight w = n0/n1 = 122.5 | ln w = 4.808 | observed shift of the constant: 4.675
mean predicted probability: without weights 0.008 | with weights 0.2365 | true frequency 0.0081
at 0.5 with weights: precision 0.049, recall 0.863 (FP 2432, FN 20)
mean probability after correction: 0.0098
```

The findings confirm the theory. The weight is $w\approx122$, so $\ln w\approx4.81$; the constant of the model moved by $4.68$, very close to the predicted value. The mean probabilities go from 0.8% (the true frequency) to **23.7%**: they are **wrong**, inflated, as the calculation predicts. If we correct them by dividing the odds by $w$ ($p=\frac{p_w}{p_w+(1-p_w)\,w}$), the mean falls back to 1.0%, much closer to the true frequency (0.8%); the remaining gap comes from the fact that the model is not perfectly specified. The ROC-AUC stays practically that of the unweighted model (0.923 against 0.921) and the rank correlation between the two scores is 0.985: **overall, the ranking has hardly changed**.

So what is weighting for? For **moving the implicit threshold**. With a threshold of 0.5, the weighted model declares "fraud" as soon as the *inflated* probability exceeds 0.5, which corresponds to a much lower real probability. Recall goes from 0.103 to **0.863**: out of 146 frauds, it finds 126. But precision collapses to 0.049: it triggers 2,432 false alarms, against 9 before. We have gained 111 extra detections (from 15 to 126), at the price of about 2,400 more pointless checks. Is it a good deal? **That depends only on the costs** (4.3.5).

> ⚠️ **With weights, probabilities are no longer probabilities.** If you need reliable probabilities (to put a figure on a risk, to compute an expected gain), **correct them** as above or recalibrate them (section 5.2). If you only use the ranking, weighting changes the ROC-AUC very little, but it can alter the top of the ranking (here, the PR-AUC of the logistic regression goes from 0.260 to 0.187; table in 4.3.3).

For tree-based models, the mechanism is a little different: the weights change the importance of each example in the computation of impurities and gradients (chapter 2), so that the **models themselves** differ, not only their probabilities. On our data, boosting without correction gets a PR-AUC of 0.625 and weighted boosting 0.643: a difference too small, with 146 test frauds, to be told apart from chance (4.3.6).

### 4.3.3 Random resampling

The second family of remedies acts on the **data**: we rebalance the training sample before learning.

- **Undersampling** removes examples of the majority class at random. For instance, we keep 5 non-frauds for 1 fraud. Fast, but we **throw data away**: here, more than 95% of the normal orders.
- **Oversampling** copies examples of the minority class at random until the classes are equal. We lose nothing, but we duplicate: the model sees the same fraud dozens of times and may **memorize** it.

An example worked by hand: 1,000 orders including 10 frauds. Undersampling at 5 to 1 keeps the 10 frauds and 50 normal orders drawn at random, that is, 60 rows; oversampling to equality keeps the 990 normal orders and copies each of the 10 frauds 99 times, that is, 1,980 rows.


```text
          treatment  ROC-AUC  PR-AUC  precision at 0.5  recall at 0.5
               none    0.921   0.260             0.625          0.103
   balanced weights    0.923   0.187             0.049          0.863
  undersampling 5:1    0.921   0.220             0.119          0.534
random oversampling    0.923   0.187             0.049          0.863
```

Here random oversampling gives, to three decimals, the same results as the balanced weights (same AUC, same precision, same recall): the draw copies each fraud $w$ times **on average**, and copying each fraud $w$ times or weighting it by $w$ are, for a logistic regression, one and the same operation. Undersampling places the tradeoff elsewhere (precision 0.119, recall 0.534): we rebalanced to 5 to 1, not 1 to 1, so the shift of the probabilities is smaller. None of the three strategies improves the ROC-AUC (0.921 to 0.923): they **move the operating point**, they do not make the model better.

> ⚠️ **Resampling before splitting is a data leak.** If you oversample the complete table and **then** split it into training and validation (or run a cross-validation), the copies of the same fraud end up on both sides: the model is "tested" on examples it has already seen. The score becomes absurd. We measure it in 4.5. The rule: resampling only applies to the **training folds**, inside the pipeline.

### 4.3.4 The decision threshold: the forgotten lever

A classification model produces a **probability**; the **decision** ("fraud" or not) comes from a **threshold**: we declare "fraud" if the probability exceeds $s$. There is no reason why a threshold of 0.5 should be the right one: it is optimal only if both errors cost the same and if the probabilities are faithful. Varying $s$ moves the model along its **precision-recall curve**: a low threshold detects more frauds (high recall) but triggers more false alarms (low precision), a high threshold does the opposite.


![Precision-recall curves of three models on the 18,000 test orders: boosting clearly dominates the logistic regression, and weighting hardly moves the curve itself.](figures/ch04-precision-recall.png)

The figure says the essential. Boosting dominates the logistic regression over the **whole** range (for example, at a recall of 0.5, it keeps a far higher precision). And weighting the boosting model or not hardly changes the curve: the two curves more or less overlap. **A precision-recall curve is the map of all the possible tradeoffs; choosing a threshold means choosing a point on this map.**

Where should we stand? Not by looking at the test set (choosing the threshold on the test is, once again, a leak): we choose it on **out-of-fold predictions** of the training set, obtained by cross-validation, then we apply it to the test set.


With boosting, the threshold that maximizes F1 on the out-of-fold predictions is $s=0.42$; on the test set, it gives an F1 of 0.598 (precision 0.678, recall 0.534), against 0.601 at the 0.5 threshold (precision 0.710, recall 0.521). **No difference**: F1 gives the same weight to both errors and the probabilities of the boosting model are well calibrated, so the 0.5 threshold was already almost optimal for this criterion. Optimizing a threshold is only useful **for a criterion that matches the real use**; F1 is rarely that criterion. The next section starts from the costs.

### 4.3.5 The cost view

The best threshold is not the one that maximizes an abstract metric, it is the one that **minimizes what the errors cost**. Suppose that an undetected fraud costs on average $c_{FN}=100$ dollars (lost goods), and that a false alarm costs $c_{FP}=5$ dollars (manual check). For an order whose **true** probability of fraud is $p$:

- if we let it through, the expected cost is $p\times c_{FN}$;
- if we block it for checking, the expected cost is $(1-p)\times c_{FP}$.

We block when the second is smaller than the first:

$$p\,c_{FN}>(1-p)\,c_{FP}\quad\Longleftrightarrow\quad p>\frac{c_{FP}}{c_{FP}+c_{FN}}.$$

The **optimal threshold** depends only on the ratio of the costs: $s^\star=\frac{5}{105}\approx0.048$ here. A fraud costs twenty times more than a false alarm, so we must block as soon as the probability exceeds 4.8%. This formula assumes that the probabilities are **calibrated**: those of the unweighted boosting model roughly are, those of a weighted model are not (4.3.2).


```text
                                    decision rule  total cost on the test set ($)
                          threshold 0.5 (default)                            7155
                      theoretical threshold 0.048                            5575
threshold minimizing the out-of-fold cost (0.025)                            5420
                            no alert (lazy model)                           14600
weighted boosting, threshold 0.5: cost $4595; at the corrected equivalent threshold 0.86: $5365
cost of weighted boosting at 0.5 minus cost of boosting at the theoretical threshold, in dollars:
mean -1031, 95% interval [-2198, -37]
```

![Total cost of the decision errors on the 18,000 test orders as a function of the threshold, for boosting: the cost is lowest for low thresholds, well below 0.5.](figures/ch04-cost-threshold.png)

In code, applying a threshold is a simple comparison of the predicted probability:

```python
proba = gb.predict_proba(Xb)[:, 1]            # fraud probability of each test order
alert = proba >= 0.048                        # block as soon as the probability exceeds the threshold
print(alert.sum(), "orders blocked out of", len(alert))
```
<!--output-->
```text
231 orders blocked out of 18000
```

The table and the figure say three things. (1) The default threshold of 0.5 is **the most expensive** of the three thresholds in the table: \$7,155. (2) The theoretical threshold of 0.048 cuts the cost by 22% (\$5,575), and the threshold that minimizes the cost on the out-of-fold predictions (0.025) gives a similar result (\$5,420): with 146 frauds, the formula is enough, without hunting for the exact threshold. (3) Blocking nothing would cost \$14,600.

**Weighted** boosting, at its default threshold of 0.5, costs \$4,595: less than all the previous rows. This should not be seen as a miracle of weighting. The weights changed the **trees themselves**, not only the probabilities (4.3.2). And the advantage, \$1,031 on average, is measured with a wide margin (95% interval by bootstrap of the test set: from −\$2,198 to −\$37): it barely excludes zero, but the bootstrap only resamples the test set and **ignores the variability due to training**. With 146 frauds, remember above all the solid finding: **the default threshold is bad** as soon as the errors do not cost the same.

> 💡 **The role of weights, revisited.** Weighting the classes, resampling and moving the threshold are **three ways to get the same effect**: changing the tradeoff between false negatives and false positives. If you know your costs, the cleanest way is to **let the model learn faithful probabilities, then choose the threshold from the costs**. Weights and resampling are conveniences when the algorithm learns poorly from rare positives, not goals in themselves.

### 4.3.6 Comparing honestly: and moderate imbalance?

With 146 test frauds, any comparison of two strategies carries a **large uncertainty**. Let us measure it with a bootstrap of the test set (Volume I, section 3.3.5): we resample the 18,000 test orders 500 times, and observe the spread of the PR-AUC.


```text
boosting           mean 0.623  95% interval [0.543, 0.701]
weighted boosting  mean 0.642  95% interval [0.561, 0.716]
difference         mean 0.020  95% interval [-0.028, 0.072]
```

The intervals of the PR-AUC of boosting and weighted boosting **overlap widely**, and the interval of their difference contains zero. We have **no evidence** that weighting improves the ranking of the boosting model; only the shift in the decision threshold is real.

That leaves the case of **moderate imbalance**, that of customer churn (14%). Do the same strategies change anything there?


```text
            model  ROC-AUC  PR-AUC  precision at 0.5  recall at 0.5
         boosting    0.899   0.655             0.689          0.458
weighted boosting    0.899   0.663             0.504          0.717
```

With 14% of positives, the two models have almost the same ranking (similar ROC-AUC and PR-AUC); weighting mostly moves the precision-recall tradeoff at 0.5, as before. **An imbalance of this order calls for no special treatment**: a good model, reliable probabilities, and a threshold chosen according to the use (for example, contacting the 10% of customers most at risk, if that is what the customer service team can handle). The precautions of this section come into their own when the rare class falls below a few percent.

> ✅ **Key takeaways (imbalanced classes).** (1) Judge with precision, recall and PR-AUC, never with accuracy. (2) Class weights and resampling **shift the probabilities and the implicit threshold**; in general, they do not improve the ranking. (3) The **decision threshold** is chosen from the costs, on out-of-fold predictions, never on the test set. (4) Resample only inside the training folds. (5) With few test positives, **put a figure on the uncertainty** of your comparisons.

> 📒 **Practice.** Workbook, chapter 4: application 4.5 (comparing all the strategies on the frauds) and application 4.6 (choosing a threshold from the costs); exercises 4.9 to 4.11.


## 4.4 ➕ Going further: feature selection methods

> 🧭 **Optional section.** It goes deeper into the feature selection seen in 4.2: the three main families of methods, and above all the trap that makes most selections too optimistic. You can skip it on a first reading.

When a dataset has dozens or thousands of features, we want to keep **a useful subset**: for models that are faster, easier to read, less prone to overfitting. The methods are classified by **the moment** when they step in, relative to the model.

### 4.4.1 Three families of methods

**Filter methods** judge each feature **before** the model, with a statistic that does not depend on it. They are fast and simple, but look at the features **one by one**, so they ignore interactions.

**Wrapper methods** **try out** subsets by training the model and measuring its performance. They take into account the interactions and the chosen model, but they are expensive: each trial is a complete training run.

**Embedded methods** select **during** learning: an $\ell_1$ penalty that sets coefficients to zero, or the importances that a tree computes as it is built. They are the best compromise between cost and quality, with biases of their own.

### 4.4.2 Filters: mutual information and $\chi^2$

The most general filter is **mutual information**. For a feature $X$ and the target $Y$, it measures how much knowing $X$ reduces the uncertainty about $Y$:

$$I(X;Y)=\sum_{x,y}p(x,y)\ln\frac{p(x,y)}{p(x)\,p(y)}.$$

It is zero if and only if $X$ and $Y$ are **independent**, and it captures any dependence, not only linear. Unlike a correlation, it sees a U-shaped relationship or one with a threshold. For two **categorical** variables, the $\chi^2$ test of independence (Volume I, section 3.4.6) plays a similar role: we keep the features whose link with the target is the most significant.

An example worked by hand, with two binary variables and 100 customers, 20 of whom leave. If 50 customers received a promotion and 10 of them leave (as many as in the other half), the promotion brings no information about churn: $I=0$. If instead 18 of the 20 churners come from the "no promotion" group, then knowing that a customer had the promotion greatly changes the probability that they leave: $I>0$.

### 4.4.3 Wrappers: RFE and forward selection

**Recursive feature elimination** (RFE) trains the model with all the features, eliminates the least important one (for example the one with the smallest coefficient in absolute value), and starts again until the desired number remains. **Forward selection** does the opposite: we start from zero features and add, at each step, the one that improves the cross-validated score the most.

For $p$ features, forward selection up to $k$ features requires about $p+(p-1)+\dots$ trials, that is, of the order of $kp$ cross-validations: reasonable for 14 features, prohibitive for 5,000.

### 4.4.4 Embedded methods: $\ell_1$, tree importances, permutation

The **$\ell_1$ penalty** (Lasso, Volume II, section 1.5) sets the coefficients of the least useful features to zero: selection is a side effect of learning. It assumes **standardized** features (4.1.3).

The **impurity importance** of a forest or a tree adds up, for each feature, the reduction in impurity obtained at all the nodes where it is used. It is free, but **biased**: a continuous feature, or one with many levels, offers more possible thresholds, hence more opportunities to reduce the impurity **by chance**, even if it is pure noise.

**Permutation importance** corrects this flaw. We train the model, then measure the drop in performance on a **validation** set when we **shuffle at random** the values of a single feature (which destroys its link with the target while preserving its distribution). The larger the drop, the more the feature matters; a noise feature causes no drop.

#### What do they choose on our customers?

To the 14 numerical features we add **five features of pure noise** (drawn at random, with no link to the target: three continuous and two discrete), and we compare the methods. All the selections are computed on the training set; permutation importance uses a part of the training set put aside as validation.


```text
                              method  features kept  of which noise  test AUC (logistic)
all the features (14 real + 5 noise)             19               5                0.857
                  mutual information              8               0                0.855
                                 RFE              8               0                0.857
                   forward selection              8               0                0.858
                          L1 penalty             14               3                0.858
                permutation (forest)              8               1                0.858

impurity importance (forest), noise features:
 noise_continuous_1  noise_continuous_2  noise_continuous_3  noise_discrete_1  noise_discrete_2
              0.038              0.0382              0.0359             0.021            0.0241
impurity importance, median of the 14 real features: 0.0435
permutation importance, noise features:
 noise_continuous_1  noise_continuous_2  noise_continuous_3  noise_discrete_1  noise_discrete_2
             0.0003             -0.0008               0.001           -0.0002              -0.0
```

Three methods (mutual information, RFE, forward selection) each keep 8 features out of 19 and **none of the five noise features**. The $\ell_1$ penalty (with $C=0.05$) keeps 14 of them, including **three noise features**: at this level of penalty, it leaves small nonzero coefficients; its result depends on the parameter $C$, to be tuned by cross-validation (chapter 1, section 1.5). The selection by permutation from a forest lets one noise feature (`noise_continuous_3`) into its top eight.

As for performance, **no selection improves the AUC**: from 0.855 to 0.858 for all the subsets, against 0.857 with the 19 features. Here selection therefore does not serve performance but **simplicity**: a model with eight features is as good as a model with nineteen, and easier to explain and maintain.

The contrast is sharper on the **importances**. In the forest, the three **continuous** noise features get an impurity importance of 0.036 to 0.038, almost that of the median real feature (0.0435); permutation importance brings them back to 0.000 ± 0.001, while it gives 0.046 to recency.

> ⚠️ **Impurity importance can reward noise.** The three **continuous** noise features get an impurity importance of 0.036 to 0.038, because they offer many thresholds to try (and the two discrete noise features, with twelve levels, 0.021 to 0.024); permutation importance, measured on a validation set, brings them back close to zero. To decide which features to keep, prefer permutation (section 5.3).

### 4.4.5 The trap: selecting before validating

Here is the most widespread mistake in all of feature selection. You have many features and few customers; you start by **choosing the features most strongly linked to the target on the whole dataset**, then you **evaluate** the model on these features by cross-validation. The result looks excellent. It is false.

To see it, take the extreme case: 150 customers, 500 **entirely random** features, and a target **decided by a coin toss**, hence with no link to the features. No model can do better than chance (AUC of 0.5). We repeat the experiment in two ways, on 40 different datasets.

- **Selection before the cross-validation (wrong)**: we keep the 20 best-ranked features on the 150 customers, then we cross-validate on these 20 columns.
- **Selection inside the cross-validation (right)**: the selection is part of the `Pipeline`, so it is redone at each fold on the training folds only.


```text
selection BEFORE the cross-validation: mean AUC 0.831 (min 0.762, max 0.909)
selection INSIDE the cross-validation: mean AUC 0.510 (min 0.351, max 0.663)
```

![Distribution of the cross-validated AUC over 40 simulated datasets where the target is pure chance: selecting features before the validation gives a deceptively high AUC, selecting them inside the validation stays around 0.5.](figures/ch04-selection-bias.png)

The contrast is total. When we select first, **all** the simulated datasets give an AUC well above 0.5 (from 0.76 to 0.91, mean 0.83) for data with no information at all; when we select inside the validation, we honestly find chance level again (mean 0.51, from 0.35 to 0.66 depending on the dataset, which is also a reminder that a single AUC on 150 customers is very noisy). Why? Among 500 random features, there are always 20 that, **by luck**, resemble the target on these 150 customers; the selection chose them *by looking at the labels of all the customers, including those of the validation folds*. The validation fold is no longer untouched: the information about its labels was used to choose the columns.

> ⚠️ **Absolute rule.** Any operation that **looks at the target** (feature selection, choice of thresholds, target encoding, tuning) must be **inside** the validated pipeline, redone fold by fold. And once the final model is chosen, the test set must be used only **once**, at the end.

> ✅ **Key takeaways (selection).** Filter: fast, blind to interactions. Wrapper: faithful to the model, but expensive. Embedded: a good compromise. Prefer **permutation importance** to impurity importance. And put the selection **inside the pipeline**: otherwise the cross-validation is distorted.

> 📒 **Practice.** Workbook, chapter 4: application 4.7 (comparing filter, wrapper and embedded methods, and reproducing the selection trap); exercise 4.12.


## 4.5 ➕ Going further: SMOTE and its variants

> 🧭 **Optional section.** It presents the best-known resampling method for rare classes and, above all, shows on our data **when it is of no use**. You can skip it on a first reading.

Random oversampling (4.3.3) copies the rare examples. Its flaw is obvious: it makes **exact duplicates**, which the model can learn by heart. The idea of **SMOTE** (*Synthetic Minority Over-sampling TEchnique*, Chawla et al., 2002) is to create examples that are **new but plausible**, by **interpolating** between neighboring rare examples.

### 4.5.1 The idea: interpolating between neighbors

To make a synthetic example, SMOTE proceeds as follows:

1. choose at random an example of the rare class, $x$;
2. find its $k$ nearest neighbors **within the rare class** (by default $k=5$) and choose one of them at random, $x'$;
3. draw a number $\lambda$ at random between 0 and 1, and create the point $x_{\text{new}}=x+\lambda\,(x'-x)$, on the segment that joins $x$ to $x'$.

We repeat until we reach the desired balance. Here is an example worked by hand with a real fraud from our training set and its **nearest neighbor** among the frauds, described by two features (the amount and the age of the account in days):


```text
types of the two frauds (1 = new account, 2 = account takeover): [1, 1]
fraud 1: [72.4  2. ] | fraud 2: [77.4  1. ]
synthetic point for lambda = 0.4: [74.4  1.6]
```

The first fraud is an order of \$72.40 on an account that is 2 days old; its nearest neighbor among the frauds is an order of \$77.40 on a 1-day-old account (both are frauds of the same type, the "new account"). For $\lambda=0.4$, the synthetic point is $x_1+0.4\,(x_2-x_1)$, that is, an order of about \$74.40 on an account aged 1.6 days: a plausible "cousin" of the two frauds, located 40% of the way from the first to the second.


![Left: frauds (red) and normal orders (gray) in the plane (amount, age of the account) on a logarithmic scale. Right: the synthetic examples created by SMOTE (orange crosses) line up on segments between neighboring frauds and stay in the fraud zone.](figures/ch04-smote.png)

The figure shows the mechanism and its limit. The orange crosses lie **between** neighboring frauds: SMOTE fills the holes in the region of the frauds. The frauds form **two** clear **groups** here (the very recent accounts, at the bottom, and the older accounts mixed with the normal orders, at the top), and since the $k=5$ neighbors of a fraud are almost always in the same group, the synthetic points stay inside each one: the empty space between the two groups is not filled. But the algorithm **assumes that the region of the frauds is compact**: that any point on a segment between two neighbors is a plausible fraud. If a group is small, if $k$ is large or if a segment crosses a zone of normal orders, the synthetic points become false. Finally, notice that the top group is **entirely mixed with the normal orders**: adding synthetic frauds there does not make them any easier to separate.

### 4.5.2 The variants

Several variants correct flaws of the basic algorithm. They are all available in the `imbalanced-learn` library (`imblearn`).

| Variant | Idea | When to consider it |
|---|---|---|
| **Borderline-SMOTE** | creates points only **near the boundary**: from the rare examples most of whose neighbors belong to the normal class | you want to strengthen the zone of uncertainty rather than the core of the class |
| **ADASYN** | creates more points for the **difficult** rare examples (surrounded by normal neighbors), fewer for the easy ones | the classes are strongly mixed |
| **SMOTE-NC** | handles **categorical** features: the category of the synthetic point is the most frequent among the $k$ neighbors | nonnumerical features are mixed with numerical ones |
| **SMOTEN** | variant for features that are **all** categorical | entirely categorical data |

All of them share the same limit: they **invent examples** from existing ones, so they create no new information about the rare class. They only **fill** the region already observed.

### 4.5.3 In a pipeline, and only in the training folds

Like everything that learns from the data, SMOTE must only be applied to the **training** set. The `imbalanced-learn` library provides a `Pipeline` that guarantees it: the resampling step runs **only during `fit`**, never when predicting or evaluating on the validation fold.

```python
from imblearn.pipeline import Pipeline
from imblearn.over_sampling import SMOTE
from sklearn.model_selection import cross_val_score

pipe = Pipeline([("scale", StandardScaler()),
                 ("smote", SMOTE(k_neighbors=5, random_state=0)),
                 ("model", LogisticRegression(max_iter=3000))])
scores = cross_val_score(pipe, Xa, ya, cv=5, scoring="average_precision")
print(f"Cross-validated PR-AUC: {scores.mean():.3f} (± {scores.std():.3f})")
```
<!--output-->
```text
Cross-validated PR-AUC: 0.212 (± 0.021)
```

### 4.5.4 Do we really need to resample? An honest comparison

Let us compare, by 5-fold cross-validation on the 42,000 training orders, the strategies of 4.3 and 4.5 for two models. Each number is the mean over 5 folds, with its standard deviation from one fold to another.


```text
           model and treatment         ROC-AUC          PR-AUC
        logistic, no treatment 0.907 (± 0.019) 0.280 (± 0.059)
    logistic, balanced weights 0.910 (± 0.018) 0.219 (± 0.041)
logistic + random oversampling 0.911 (± 0.018) 0.218 (± 0.041)
              logistic + SMOTE 0.908 (± 0.020) 0.214 (± 0.039)
   logistic + Borderline-SMOTE 0.907 (± 0.018) 0.195 (± 0.028)
             logistic + ADASYN 0.908 (± 0.020) 0.212 (± 0.038)
        boosting, no treatment 0.950 (± 0.010) 0.575 (± 0.040)
    boosting, balanced weights 0.966 (± 0.013) 0.544 (± 0.072)
              boosting + SMOTE 0.945 (± 0.011) 0.500 (± 0.033)
```

Three lessons emerge.

1. **Boosting dominates the logistic regression**, whatever the treatment: PR-AUC of 0.50 to 0.58 against 0.19 to 0.28. The choice of the model weighs far more than that of the treatment.
2. **Resampling does not improve the PR-AUC; it lowers it.** For the logistic regression, from 0.280 (no treatment) to 0.195–0.219 with weights, oversampling, SMOTE or its variants; for boosting, from 0.575 to 0.544 with weights and to 0.500 with SMOTE. The differences between the variants of SMOTE (0.195 to 0.214) are no larger than the standard deviation from one fold to another (0.03 to 0.04): **none of them stands out**.
3. The ROC-AUC does not say the same thing: it stays stable (0.907 to 0.911 for the logistic regression) or rises a little with the weights (0.950 to 0.966 for boosting). Two ranking metrics, two verdicts: a reminder that the **PR-AUC**, focused on the top of the ranking, is the relevant measure when the class is rare.

#### The mistake never to make

What happens if we rebalance **the whole table first**, then run the cross-validation on the result? This is a very common beginner's mistake, because it looks innocent.


```text
boosting, random oversampling BEFORE the cross-validation: PR-AUC 1.000
boosting, SMOTE BEFORE the cross-validation              : PR-AUC 0.999
```

The scores soar to **1.000** (random oversampling) and **0.999** (SMOTE): an almost perfect model on a problem that the same boosting model, evaluated correctly, only solves with a PR-AUC of 0.575. No magic here: with oversampling before the split, the **copies of the same fraud end up on both sides** of the validation; with SMOTE, the synthetic points are interpolations between neighboring frauds, some of which are in the validation fold. The model is evaluated on examples it has, in practice, already seen.

> ⚠️ **Resample inside the pipeline, never before.** The validation set (and the test set) must contain **only real examples, in their real proportion**. It is the only way to know how the model will behave in production, where frauds will be neither duplicated nor synthetic.

### 4.5.5 What should we remember about SMOTE?

For today's models (boosting, forests), our results point the same way as the experience of many practitioners: **SMOTE is rarely better than simply weighting the classes or adjusting the threshold**, and it can degrade the probabilities and the ranking (here, the PR-AUC of boosting goes from 0.575 to 0.500). Its value is clearer for models that learn poorly from very few positives (some neural networks, distance-based models), or when you have **no** way to apply weights. Before using it:

1. **measure** the performance without resampling, with weights, with a threshold chosen from the costs (4.3);
2. if you resample, do it **inside the pipeline**;
3. **recalibrate** the probabilities afterwards (section 5.2), because they are distorted.

> ✅ **Key takeaways (SMOTE).** SMOTE creates rare examples by interpolating between neighbors; its variants (Borderline, ADASYN, SMOTE-NC) change the zone or the type of features. It adds no information, it is sensitive to the shape of the rare class, and on tree-based models it rarely does better than weights or the threshold. **Inside the pipeline, or not at all.**

> 📒 **Practice.** Workbook, chapter 4: application 4.8 (SMOTE and its variants in a pipeline, and the resampling leak); exercises 4.13 and 4.14.


## Chapter 4 summary

You can now:

- **prepare the features according to the model**: encode a categorical feature (one-hot, ordinal, frequency, target), scale (standardization, min-max, robust, quantile) when the model compares distances or penalizes coefficients, correct skewness (logarithm, Box-Cox, Yeo-Johnson) when it really helps, and **know that trees do not need any of this scaling**;
- **use target encoding without leakage**: out-of-fold computation and smoothing, and why the naive computation turns noise into "signal" (AUC of 0.678 in training, 0.510 on the test set);
- **handle missing values** by understanding their mechanism (MCAR, MAR, MNAR, structural), add a **missingness indicator** when being missing is informative, and never impute before the split;
- **assemble a `Pipeline`** with `ColumnTransformer`, so that everything that is learned is learned on the training folds only;
- **build business features** (ratios, rates, RFM, situation indicators, interactions, cyclical features), **discover thresholds on the training set**, and understand that a simple model equipped with the right features can match a flexible one (AUC of 0.900 for the enriched logistic regression, the same as boosting);
- **spot data leakage** with the question "when is this value known?": no statistic detects it for certain;
- **deal with imbalanced classes**: never judge on accuracy, read precision, recall and PR-AUC, understand that **weights and resampling shift the probabilities and the threshold** without improving the ranking, and choose the **threshold from the costs** ($s^\star=\frac{c_{FP}}{c_{FP}+c_{FN}}$) on out-of-fold predictions;
- (optionally) **compare the selection methods** (filter, wrapper, embedded), prefer **permutation** importance, and **put the selection inside the cross-validation**; **use SMOTE and its variants** in a pipeline, knowing that it does not always improve things, and that applied before the validation it produces absurd scores.

The common thread of the chapter fits in one sentence: **what learns, learns on the training set, and only there**. Target encoding, imputation, scaling, choice of thresholds, feature selection, resampling: six ways to cheat inadvertently, which the `Pipeline` and cross-validation make impossible when they are used properly.

Chapter 5 takes up the question that concludes all modeling: **how do we judge a model, trust it and explain it?** Metrics suited to the problem, calibration of probabilities, interpretability (permutation importance, SHAP, LIME), then fairness and uncertainty.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.8 and exercises 4.1 to 4.14.
