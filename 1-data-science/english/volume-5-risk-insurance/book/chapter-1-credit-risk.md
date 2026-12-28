# Chapter 1: Credit Risk and Scoring

> "To lend is to bet on a person's future with someone else's money. The score is the way we write down that bet."

The previous volumes taught you how to **build and validate** predictive models. This volume puts them to work in a particular trade: **measuring risks that are paid for in dollars**, by a bank that lends and by a mutual insurer that insures. The first of these risks is the oldest and the best formalized: the risk that a borrower **does not repay**. This is **credit risk**.

Every day, a lender decides on hundreds or thousands of applications: accept or decline, at what rate, with what limit. It cannot examine them one by one; it needs a **rule** that turns the information in an application into a number, the **score**, and a rule that turns that number into a decision. This rule must be **effective** (it separates good payers from bad ones), **stable** (it does not collapse when the customers change), **explainable** (we can tell a customer why they were declined, and the regulator why the model is sound) and **calibrated** (when it announces 3% defaults, about 3% of the loans default). The first three sections of the chapter follow this thread: we **build a scorecard** (1.1), we **compare it with more flexible models** (1.2), then we **measure what it is worth** with the indicators of the trade (1.3): the Gini, the KS and the ROC curve. Three optional sections extend the work toward what accounting and regulation require: **WOE and IV** to bin features properly (1.4), the **expected credit losses** of the IFRS 9 standard with their three components PD, LGD and EAD (1.5), and the **migration matrices** of ratings (1.6).

> 🧭 **What this chapter assumes.** Logistic regression (Volume II, section 2.2), validation and metrics (Volume III, chapters 1 and 5, in particular 5.1 and 5.2 for the AUC and calibration) and the notion of drift (Volume IV, section 4.7). We recall the essentials when they are needed.

## The path of this chapter

| Section | Question | Central idea |
|---|---|---|
| 1.1 | How is a scorecard built? | Frame, bin, estimate on the WOEs, convert into points |
| 1.2 | Is a scorecard as good as a more flexible model? | On these data, almost: the shape of the effects matters more than the algorithm |
| 1.3 | How do we measure a score? | Gini, KS, calibration, stability, uncertainty |
| ➕ 1.4 | How do we bin features without going wrong? | WOE, IV, monotonic merging, pitfalls |
| ➕ 1.5 | How much will the portfolio lose? | PD × LGD × EAD, IFRS 9 stages, scenarios |
| ➕ 1.6 | How do ratings evolve? | Transition matrices, the cycle, PD over several years |

## The data of this chapter

> 📦 **Simulated data.** All the files in this chapter are **simulated** (fixed seeds, generator `build/risk_data5.py`), except for a detour through a **real** dataset in section 1.3 (credit card customers, UCI source, CC0 license, Yeh and Lien, 2009). The bank is fictional. Because the data are simulated, we know the **programmed truth** and reveal it when it sheds light on a study: in real life, nobody gives it to you.

- `consumer_loans.csv`: **40,000 consumer loans**, described **at origination**, with the outcome observed twelve months later (`default_12m`, about 6%).
- `recoveries.csv`: 6,000 loans **in default**, with the loss actually suffered (section 1.5).
- `revolving_defaults.csv`: 8,000 revolving credit lines in default (section 1.5).
- `ifrs9_portfolio.csv`: 20,000 outstanding loans, with their probability of default at origination and today (section 1.5).
- `macro_default_rates.csv`: 80 quarters of economic conditions and portfolio default rates (sections 1.3 and 1.5).
- `ratings_panel.csv`: 5,000 borrowers rated every year for ten years (section 1.6).


Here is what an application looks like: ten pieces of information known **at the time of the application**, and the outcome.

```python
print(tr.drop(columns="loan_id").head(3).T.to_string())
```
<!--output-->
```text
                         37690       20231    31011
age                         30          21       66
annual_income          15010.0     25950.0  41940.0
job_tenure                 7.8         0.8      8.4
housing                   free       lease     free
purpose             renovation  renovation     auto
amount                 18900.0      4000.0   6000.0
term_months                 36          60       60
debt_ratio               0.519        0.06    0.331
incidents_12m                0           0        0
relationship_years        12.7         7.1      4.4
default_12m                  0           0        0
```

The features are those of a consumer loan application: age, annual income, job tenure, housing, purpose of the loan, amount and term, the **debt ratio** (monthly debt payments, including the new installment, divided by income), the number of payment incidents in the last twelve months, and the length of the relationship with the bank. Two features have **missing values**: income (5%) and job tenure (7%). We will see that the second is missing **more often among risky borrowers**: a missing value is not neutral.

The data are split **once and for all** into a **development** sample (70%, 28,000 loans) and a **test** sample (30%, 12,000 loans), both with the same proportion of defaults. We do not touch the test sample during construction (bins, coefficients); it is then used to measure candidates **fixed in advance**, with no tuning done while looking at it.


> 📒 **Practice.** Workbook, chapter 1: all the applications start from these files; begin with application 1.1.


## 1.1 Building a scorecard

This section walks through the making of a **scorecard**, in the order a credit analyst follows: frame the problem, cut each feature into bins, estimate the weights, then translate the result into points that can be read and audited. It is a very old craft of applied statistics, and it has left a solid practice: a scorecard is **simple to explain**, **easy to check** and **hard to derail**.

### 1.1.1 A score, a decision

A **score** is a number attached to an application, built so that the order of the numbers reproduces the order of the risks. By convention in this chapter, **a high score signals a safe application**. The score decides nothing by itself; it feeds three decisions:

- **accept or decline**: we set a **cutoff** below which the application is declined or sent to a human for review;
- **set the price and the limit**: a riskier borrower pays a higher rate or receives a smaller amount, because the bank must cover its expected losses (section 1.5);
- **monitor the portfolio**: grouped into risk classes (a **master scale**), the scores give **probabilities of default** by class, which accounting and regulation reuse (chapter 4).

The vocabulary is that of the trade: a customer who defaults within the observation period is a **bad**, the others are **goods**. The **odds** of a group are the ratio of goods to bads; odds of 50 to 1 correspond to 2% of bads. A score is really **odds written in points**, and this is what makes a scorecard readable: we come back to it in 1.1.5.

> 💡 **Why a scorecard rather than a more powerful model?** Because the gain in accuracy from a flexible algorithm is often small compared with the cost of its opacity: we must be able to justify a refusal to a customer, show the supervisor that the model makes sense, and monitor it with proven tools. Section 1.2 measures this gain **on our data** instead of assuming it.

### 1.1.2 Framing the problem

Before the first regression, four framing decisions determine what the score *means*.

**The population.** We model **the people the decision applies to**: here, individuals applying for a consumer loan. We exclude whatever calls for a different treatment (business loans, proven fraud, very different products). Mixing populations that do not obey the same laws is the leading cause of disappointing scores.

**The definition of default.** It is a **convention** and must be written down in black and white: for example, *a payment 90 days or more past due on a material amount*, or an event showing that the customer will probably not pay (restructuring, insolvency proceedings). The choice affects everything: a 30-day threshold produces many more "bads" (and more noise), a 180-day threshold produces fewer of them, and later. Here, `default_12m` equals 1 if the loan defaulted within the twelve months following its origination.

**The two windows.** The score must predict the future from what we **know on the application date**. So we distinguish the **observation window** (the past, where the explanatory features come from) and the **performance window** (the future, where we look at whether default occurs):


![The two windows of a credit score: we describe the customer with what we know on the application date, and we measure default afterwards.](figures/ch01-windows.png)

The consequence is a golden rule against **data leakage** (Volume III, section 1.1): a feature computed *after* the application date, even slightly after, has no right to enter the score. In our data, `incidents_12m` counts the incidents of the twelve months **before** the application; the number of late payments on the loan itself would be an obvious leak.

⚠️ **The maturity pitfall.** A loan granted six months ago has not yet had twelve months in which to default: its "non-default" is a **truncated** observation. In a real database, we keep only loans whose performance window is complete, or we apply a correction. Our data already stop at twelve months for everyone.

**The samples.** We split into development, validation (tuning) and test. When applications are **dated**, we also validate **out of time**: development on older originations, test on the most recent ones, because the goal is to predict the future, not applications mixed in with those of the past. Our file has no dates: so we used a stratified random split, and section 1.3 shows in another way what the passing of time does to a score (the economic cycle).

### 1.1.3 Cutting into bins

A scorecard **does not use raw age**: it groups ages into **bins**. *Binning* is there for four reasons.

1. **Effects are rarely linear.** Risk does not rise steadily with age: it is high among the very young, low in midlife, a little higher among the oldest. Bins let each age group have its own level of risk, without imposing a shape.
2. **Extreme values lose their power to do harm.** An income of 4 million dollars simply falls into the last bin.
3. **Missing values have a place.** We put them in a separate bin, with its own risk (as we will see), instead of imputing them arbitrarily.
4. **The result can be read.** "Between 25 and 30 years old: 52 points" can be discussed with a customer and checked by an auditor.

Let us look at the observed default rate, age bin by age bin, on the development sample:

```python
t_age = T.woe_table(tr["age"], tr["default_12m"], "age")
print(t_age[["count", "bads", "default_rate", "woe"]].round(3).to_string())
```
<!--output-->
```text
          count  bads  default_rate    woe
bin                                       
1: <25     2121   299         0.141 -0.950
2: 25-30   2127   149         0.070 -0.173
3: 30-40   7498   410         0.055  0.093
4: 40-55  12135   558         0.046  0.276
5: 55-65   3289   183         0.056  0.073
6: 65+      830    72         0.087 -0.408
```

The default rate goes from 14.1% among the under-25s to 4.6% between 40 and 55, then climbs back to 8.7% after 65: a **U-shaped curve**. The same is true, in a different way, of the debt ratio, whose risk stays modest up to 40% and then **takes off** (37% defaults beyond 70%):


![Observed default rate by bin (error bars: 95% interval): age draws a U, the debt ratio a kink.](figures/ch01-default-by-bin.png)

How do we choose the edges? There is no single recipe, but there are **rules of caution** that the trade has settled on:

- each bin must contain **enough people** (at least a few percent of the population) **and enough bads** (a few dozen at a minimum), otherwise its rate is only noise;
- two neighboring bins must have **clearly different** rates (otherwise we merge them);
- when economic sense demands it (more debt, more risk), the order of the bins must be **monotonic**; a U shape such as that of age is accepted when we can explain it;
- we look at the **confidence intervals** (the error bars of the figure) before believing in a difference;
- we keep the bins **readable**: round edges, a small number of bins (four to eight per feature).

The edges in this chapter were chosen by hand following these rules; section ➕ 1.4 shows how to look for them systematically.

### 1.1.4 Weight of evidence and the regression

Once the bins are drawn, we replace each bin with a number that sums up its risk: the **weight of evidence** (**WOE**). For a bin $j$,

$$\text{WOE}_j=\ln\frac{\text{share of the goods in bin } j}{\text{share of the bads in bin } j}=\ln\frac{G_j/G}{B_j/B},$$

where $G_j$ and $B_j$ are the numbers of goods and bads in the bin, and $G$ and $B$ those of the whole sample. A **positive** WOE signals a bin that is safer than average; a **negative** WOE, a riskier bin; zero, an average bin. Let us compute it by hand for the under-25s of our sample: 299 bads and 1,822 goods, while the sample has 1,671 bads and 26,329 goods in total.

$$\text{WOE}_{<25}=\ln\frac{1{,}822/26{,}329}{299/1{,}671}=\ln\frac{0.0692}{0.1789}=\ln 0.387\approx-0.95.$$

These young borrowers make up 7% of the goods but 18% of the bads. The WOE is also the **difference in log-odds** between the bin and the whole sample: $\text{WOE}_j=\ln(\text{odds}_j)-\ln(\text{overall odds})$, with $\text{odds}_j=G_j/B_j$. This is what makes it so convenient: it is expressed in **the same unit as logistic regression**, the logarithm of the odds.

The scorecard then comes from a **logistic regression on the WOEs**. We predict the event "good", and each feature $k$ enters through the WOE of the bin the application falls into:

$$\ln\frac{P(\text{good})}{P(\text{bad})}=\alpha+\sum_{k=1}^{p}\beta_k\,\text{WOE}_k(x).$$

> 📐 **Why coefficients close to 1?** If the $p$ features were **independent** conditionally on the good/bad outcome, Bayes' formula would give exactly
> $$\ln\frac{P(\text{good}\mid x)}{P(\text{bad}\mid x)}=\ln\frac{P(\text{good})}{P(\text{bad})}+\sum_k \text{WOE}_k(x):$$
> all the $\beta_k$ would equal 1 (this is **naive Bayes**). In practice, the features are correlated (income and the debt ratio share information), and the regression **corrects** this redundancy by lowering some coefficients. A **negative** coefficient would be a warning sign: it would point to a feature too correlated with another, or to badly built bins.

The following call does all of this: WOE tables, replacement of the features with their WOEs, logistic regression.

```python
from sklearn.linear_model import LogisticRegression
tables = T.woe_tables(tr)                      # one WOE table per feature (bins of T.EDGES)
W_tr = T.to_woe(tr, tables)                    # each feature replaced with the WOE of its bin
lr = LogisticRegression(max_iter=2000).fit(W_tr, 1 - y_tr)     # we predict "good"
print(pd.Series(lr.coef_[0], index=W_tr.columns).round(2).to_string())
```
<!--output-->
```text
age                   0.85
debt_ratio            0.72
job_tenure            0.80
annual_income         0.65
amount                0.25
term_months           0.35
incidents_12m         0.85
relationship_years    1.04
housing               1.01
purpose               0.98
```

The coefficients range from 0.25 for the amount to 1.04 for the length of the relationship: they are **all positive**, close to 1 for housing (1.01), purpose (0.98) and the length of the relationship, and lower for features that overlap (amount, term and income, which depend on one another).

### 1.1.5 From log-odds to points

The regression produces **log-odds** $\ln(\text{goods}/\text{bads})$ for each application. We still have to write them in **points**, so that a score of 600 means something. The convention of the trade fixes two numbers:

- a **base score** attached to **base odds** (for example 600 points for odds of 50 goods to 1 bad, that is, 2% defaults);
- the **PDO** (*points to double the odds*): the number of points to add to **double the odds** (for example 20 points).

The score is an affine function of the log-odds: $\text{Score}=\text{offset}+\text{factor}\times\ln(\text{odds})$. The two conditions give the two constants:

$$\text{factor}=\frac{\text{PDO}}{\ln 2}=\frac{20}{0.6931}\approx28.85,\qquad \text{offset}=600-28.85\times\ln 50\approx487.12.$$

Let us check by hand: odds of 50 give $487.12+28.85\times3.912=600$; odds of 100 give $487.12+28.85\times4.605=620$, that is, 20 more points: the odds have doubled, the score has gained one PDO.

Since the log-odds are a sum ($\alpha+\sum\beta_k\text{WOE}_k$), the score is a **sum of points by feature**. Spreading the intercept and the offset equally over the $p$ features, bin $j$ of feature $k$ receives

$$\text{points}_{jk}=\Bigl(\beta_k\,\text{WOE}_{jk}+\frac{\alpha}{p}\Bigr)\times\text{factor}+\frac{\text{offset}}{p}.$$

To get back to a probability, we invert: $\text{odds}=\exp\bigl((\text{Score}-\text{offset})/\text{factor}\bigr)$ and $\text{PD}=1/(1+\text{odds})$. A score of 580 corresponds to odds of $\exp(92.88/28.85)\approx25$, that is, a probability of default of $1/26\approx3.8\%$.


### 1.1.6 Reading the scorecard

The result is the **scorecard**: a table, bin by bin. Here are two of its features, with the observed default rate (for reference), the WOE and the points:

```python
card = G.points_table()
print(card[card.feature.isin(["age", "incidents_12m"])].drop(columns="feature").to_string(index=False))
```
<!--output-->
```text
     bin  count  default_rate    woe  points
  1: <25   2121        0.1410 -0.950    33.3
2: 25-30   2127        0.0701 -0.173    52.4
3: 30-40   7498        0.0547  0.093    58.9
4: 40-55  12135        0.0460  0.276    63.4
5: 55-65   3289        0.0556  0.073    58.4
  6: 65+    830        0.0867 -0.408    46.6
    1: 0  21066        0.0439  0.325    64.6
    2: 1   5964        0.0942 -0.494    44.5
   3: 2+    970        0.1907 -1.313    24.3
```

We can read at a glance what the scorecard thinks: the under-25s receive 33 points, against 63 for the 40–55 group. A gap of thirty points is one and a half PDOs, so odds **about 2.8 times** better ($2^{30/20}\approx2.8$). A single incident during the year costs 20 points compared with none; two incidents or more, 40 points. The full card has some fifty rows; the workbook (application 1.1) builds it in its entirety.

The **range** of a feature's points (highest minus lowest) measures its **influence** in the scorecard:

```text
feature
debt_ratio            55.7
incidents_12m         40.3
job_tenure            35.4
annual_income         30.4
age                   30.1
relationship_years    27.0
housing               16.5
purpose                8.0
term_months            6.6
amount                 6.2
```

The debt ratio dominates (a gap of 56 points), followed by incidents (40 points), job tenure (35), income (30) and age (30); amount, term and purpose carry little weight. Now here are **three applications from the test set**, one very safe, one median, one very risky: we simply add up the points of the bin each feature falls into.

```text
           feature           safe         median           risky
               age      30-40: 59      30-40: 59         <25: 33
        debt_ratio       <0.2: 66    0.3-0.4: 59     0.4-0.5: 51
        job_tenure        10+: 75        1-3: 46         3-6: 52
     annual_income     50000+: 73    missing: 54 40000-50000: 67
            amount 7000-12000: 57 7000-12000: 57 12000-20000: 55
       term_months      24-36: 59      24-36: 59       36-48: 57
     incidents_12m          0: 65          0: 65           1: 44
relationship_years       6-12: 66        3-6: 59         1-3: 53
           housing      lease: 53        own: 66       lease: 53
           purpose   personal: 52       auto: 59    personal: 52
    TOTAL (points)            625            583             519
```


The three scores are about 625, 583 and 519 points: the safe application collects favorable bins almost everywhere (a job tenure of ten years or more, an income above \$50,000, a debt ratio below 20%), while the risky one combines an age under 25, a payment incident and a debt ratio between 40 and 50%. Since the score is a scale of odds, the gap of 106 points between the first and the third represents $106/20=5.3$ PDOs, so odds **about 40 times** more favorable ($2^{5.3}\approx40$). The median application (583 points) corresponds to a probability of default of about 3.5%.

### 1.1.7 Declined applications: reject inference

Every scorecard is built on **accepted applications**, the ones whose outcome we know. Declined applications were never funded: we will never know whether they would have defaulted. Yet the score must apply to **all applicants**, including those the old policy would have declined. This is the problem of **reject inference**: a sample **selected** by the past policy gives a distorted picture of the population that applies.

Let us simulate it, since our data contain applications that would normally have been declined. Imagine an old policy that declines debt ratios above 50% and customers with more than one incident: it accepts about 88.5% of applicants. Let us build the scorecard on these accepted applicants only, then measure it on **all** the applicants of the test set:

```text
scorecard built on  AUC on all  mean announced PD  actual default
    all applicants      0.7712             0.0593          0.0597
     accepted only      0.7156             0.0439          0.0597
```


The scorecard built on the accepted applicants **announces 4.4% defaults** when the reality is 6.0%: it underestimates the risk of the full population by about a quarter, and its ranking power drops (an AUC of 0.716 against 0.771). The reason is visible in its bins: since almost no application with a high debt ratio was accepted, the bin from 50 to 60% contains only **20 loans**, no default, and receives a **positive** WOE (+0.66), as if these applications were safer than average. The model has seen nothing of what happens outside the acceptance zone: it **extrapolates** into the void.

What can we do? No method replaces an observation, but several are known:

- **Use external information**: the outcome of these applicants with *other* lenders, obtained from a credit bureau.
- **Parceling**: give the declined applicants a probability of default taken from the scorecard of the accepted ones, increased by a prudent factor, and add them to the sample with a weight; this assumes that declined applicants **resemble** accepted ones with a similar score, which is exactly the point in question.
- **Reweight** the accepted applicants so that they represent the full population, according to their probability of acceptance; this corrects little when some zones have **no** accepted applicant at all.
- **Deliberately accept** a small random sample of applications that would have been declined, at a controlled cost: this is the only route that supplies real data, and it has a real price for the bank and consequences for the customers concerned.

⚠️ **Honesty requires us to say it.** Reject inference reduces a bias by making assumptions that cannot be verified; it does not remove it. A scorecard built on accepted applicants must be **monitored** after it goes into production, when the acceptance policy changes, because that is when the population changes and the bias appears.

> ✅ **Key takeaways.**
> - A score is **odds written in points**: $\text{Score}=\text{offset}+\text{factor}\cdot\ln(\text{goods}/\text{bads})$, with factor = PDO/ln 2.
> - The framing (population, definition of default, observation and performance windows, split) decides what the score means; we avoid **data leakage** by keeping only what is known on the application date.
> - We **cut into bins** (enough people, enough bads, readable edges, a monotonic order when economic sense demands it), we replace each bin with its **WOE**, then we estimate a **logistic regression**; coefficients close to 1 correspond to the independent case (naive Bayes).
> - The scorecard is a **sum of points** by bin; the range of the points measures the influence of a feature.
> - Declined applicants are missing from the sample: a scorecard built on accepted ones underestimates the risk of the population that applies.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 and 1.2, exercises 1.1 to 1.3.


## 1.2 Default prediction models

The scorecard of section 1.1 is a **deliberately constrained** model: bins, additive effects, points. Today's data allow far more flexible models, such as gradient-boosted trees (Volume III, section 2.4). This section asks the question a risk committee always asks: **what do we gain by giving up the scorecard, and what do we lose?** We compare three candidates **fixed in advance** on the same test sample, we look at **why** one beats another with the help of the programmed truth, then we deal with two topics specific to credit: **calibration** and **reasons for refusal**.

### 1.2.1 Three candidates

- **"Raw" logistic regression**: the features are taken as they are (age, debt ratio… as numbers), with indicators for missing values and dummies for the categories. It is the first thing a statistician tries (Volume II, section 2.2).
- **The scorecard** of section 1.1: bins, WOE, regression, points.
- **A boosting model** (LightGBM): an ensemble of trees that learns the thresholds and the interactions by itself. We examine two versions of it, free and **monotonic** (we come back to this in 1.2.4).

All three are trained on the same 28,000 loans and measured on the same 12,000 test loans. No tuning was done while looking at the test set; the boosting parameters are those of a modest setting (300 small trees with eight leaves, a learning rate of 0.03, at least 200 loans per leaf), chosen to avoid overfitting, not to win a tenth of a point.


The constrained version of boosting requires that risk **can only increase** with the debt ratio and the number of incidents, and **only decrease** with income, job tenure and the length of the relationship, so that the shape of the model remains defensible before an auditor:

```python
constraints = {"debt_ratio": 1, "incidents_12m": 1, "annual_income": -1,
               "job_tenure": -1, "relationship_years": -1}       # +1: risk can only increase
mc = [constraints.get(c, 0) for c in Xb_tr.columns]
gbm = lgb.LGBMClassifier(n_estimators=300, learning_rate=0.03, num_leaves=8, min_child_samples=200, subsample=0.8,
                         subsample_freq=1, colsample_bytree=0.8, monotone_constraints=mc, random_state=0, verbose=-1)
gbm.fit(Xb_tr, y_tr)
```


### 1.2.2 The measured verdict

The measures are those of section 1.3 (AUC, Gini = 2·AUC − 1, KS); here, let us read them in broad strokes.

```text
                         AUC   Gini     KS
raw logistic           0.762  0.524  0.396
scorecard              0.771  0.542  0.406
free boosting          0.772  0.545  0.407
monotonic boosting     0.774  0.547  0.409
logistic, true shapes  0.777  0.555  0.420
AUC interval (resampling, 95%):
  raw logistic         [0.741, 0.779]
  scorecard            [0.751, 0.789]
  monotonic boosting   [0.753, 0.790]
AUC scorecard - AUC raw logistic: +0.0097  [+0.0009, +0.0182]
AUC scorecard - AUC monotonic boosting: -0.0022  [-0.0089, +0.0040]
```


The table tells a clear story:

- The **scorecard** (AUC 0.771) does **better than the raw logistic regression** (0.762). The gap is small (one point of AUC), but the interval of the **paired** difference (the same applications in both calculations, Volume III, section 1.4) is entirely positive: it is not due to the luck of the test sample.
- **Boosting** (0.774 for the monotonic version, 0.772 for the free one) **does no better than the scorecard**: the difference of 0.002 is within the noise (the paired interval contains zero). Imposing monotonicity costs nothing here; it even helps a tiny bit.
- The logistic regression given the **true shapes** (we are about to see which ones) reaches 0.777: this is the **attainable ceiling** with these features and this sample, the measure of what the best possible models are worth. The scorecard is 0.6 point away from it.

> 🧪 **A result that is not a slogan.** We often read that "tree models beat logistic regression". On this dataset, **that is not the case**: the features are few, the truth is a sum of effects (simple shapes with no interaction), and 28,000 rows do not leave enough to learn fine interactions. On other data (the real dataset of section 1.3, where the effect of payment status is highly nonlinear), boosting wins clearly. **The right approach is to measure**, not to assume.

### 1.2.3 Why the scorecard beats the raw logistic regression: the shapes

Why do the bins help? Because the truth is **not linear**. The data were simulated with a risk whose effect on the log-odds is:

- **U-shaped for age**: $0.0012\,(\text{age}-47)^2$ (multiplied by 1.3 like all the effects in the dataset), which gives a higher risk among the young than among the over-65s, and a minimum around age 47;
- **kinked for the debt ratio**: 1.5 per unit of debt ratio (that is, 0.015 per percentage point), then 3 more per unit **beyond 50%**.

A raw logistic regression cannot represent a U with **a single coefficient**: it fits the best straight line, which **decreases** slowly with age: it says that the oldest are the safest, when they are in fact riskier than the 40–55 group. The scorecard, which gives each bin its own level, follows the curve:


![Effect of age and of the debt ratio on the log-odds of default, centered on the population: the programmed truth (black), the scorecard that follows its shape (blue), the straight line of the raw logistic regression (dashed orange) that misses the U and the kink.](figures/ch01-shapes.png)

The orange line is the best linear approximation, and it is **wrong in the places that matter**: it underestimates the risk of the very young, the oldest and the heavily indebted, who are precisely the ones we want to spot. The scorecard follows the U of age and the kink of the debt ratio in steps. Boosting, for its part, discovers them on its own through the thresholds of its trees.

⚠️ **Do not remember "the scorecard beats logistic regression", but "shapes matter".** A logistic regression to which we add a quadratic term in age and a kink in the debt ratio (the "true shapes" row of the table) does at least as well as the scorecard, without bins. The advantage of the scorecard lies elsewhere: **it finds the shapes without our having to guess them**, handles missing values properly and stays readable.

### 1.2.4 Monotonic boosting

A free gradient-boosted tree model can produce **non-monotonic** effects where economics allows none: for example a risk that *falls* when the debt ratio goes from 55% to 60%, a mere accident of a sparse sample. For a credit model, this is a **governance** problem: we cannot explain it, and a customer could improve their score by making their application worse. Monotonicity constraints forbid every tree from reversing the direction of a feature: the score function is then **monotonic** in each constrained feature.

The code in 1.2.1 shows how it is done: a list of signs, one per column. Its cost in performance is zero here. In other situations, it can be a few thousandths of AUC; **that is the price of a defensible model**. To understand the contributions in a model of this type, the methods of Volume III (section 5.3, permutation importance, SHAP) apply without change; in credit, people often prefer **reasons for refusal** based on the scorecard (1.2.6) or on contributions by feature.

### 1.2.5 Calibrating: a probability is not a rank

A score that ranks well can announce wrong probabilities. Yet credit **uses the probabilities**: to set a price, to compute the expected loss, for regulatory capital. **Calibration** (Volume III, section 5.2) checks that a group of applications announced at 3% does produce about 3% defaults. Let us group the test applications into ten groups of equal size, by the probability the scorecard announces:

```text
          n  announced  observed
group                           
1      1200     0.0094    0.0108
2      1200     0.0151    0.0167
3      1201     0.0200    0.0216
4      1199     0.0253    0.0192
5      1200     0.0314    0.0242
6      1200     0.0395    0.0500
7      1200     0.0501    0.0500
8      1200     0.0670    0.0633
9      1200     0.0995    0.1117
10     1200     0.2356    0.2292
```


The scorecard is **well calibrated**: the mean announced probability (5.9%) is that of the observed default rate (6.0%) and, group by group, the gaps stay within two standard deviations (the tenth group announces 23.6% and observes 22.9%). This is no accident: a logistic regression **is calibrated on average by construction** on its development sample. This property is lost when the population changes (section 1.3); boosting, by contrast, is not calibrated by construction and often needs recalibration (logistic or isotonic regression on its output, Volume III, section 5.2).

### 1.2.6 Explaining a refusal: the reasons

In many jurisdictions, a declined customer is entitled to know **the main reasons** for the decision, and the lender must be able to produce them (we will come back to regulation in chapter 4; the exact right depends on the country and the period, to be checked). The scorecard answers this naturally: the **reasons for refusal** (*reason codes*) are the features on which the application **loses the most points** compared with the best possible case of each feature.

```python
def reasons(i, k=3):
    """The k features where application te.iloc[i] loses the most points, compared with the best bin of the feature."""
    loss = {}
    for v in T.FEATURES:
        rows_v = pts[pts.feature == v]
        b = T.assign_bins(te.iloc[[i]][v], v).iloc[0]
        loss[v] = rows_v.points.max() - float(rows_v[rows_v.bin == b].points.iloc[0])
    return pd.Series(loss).sort_values(ascending=False).head(k).round(1)

print(reasons(three["risky"]))
```
<!--output-->
```text
age                   30.1
relationship_years    23.4
job_tenure            22.8
dtype: float64
```


For this very risky application, the three reasons are age (30 points lost compared with the best age bin), the length of the relationship (23 points) and job tenure (23 points). Notice that **a reason is not advice**: a 24-year-old customer cannot "fix" their age. The rules of some countries in fact forbid using certain features (sex, for example) in the decision; age itself is sometimes restricted. The question of **which features we are allowed to use**, and of what to do with those that act as a proxy for forbidden ones, belongs to Volume III (section 5.4, fairness) and to the local legal framework.

### 1.2.7 Choosing

The risk committee does not choose on the AUC alone. Here are the criteria that count, in the order they come up in practice:

| Criterion | Scorecard | Monotonic boosting | Free boosting |
|---|---|---|---|
| Ranking power (measured here) | 0.771 | 0.774 | 0.772 |
| Explaining a refusal | direct (points) | through contributions | through contributions |
| Guaranteed monotonicity | yes, if the bins are monotonic | yes (constraints) | no |
| Stability when the population changes | good (wide bins) | average | more fragile |
| Monitoring and validation | standard tools (PSI, tables) | standard tools + explainability | heavier |
| Handling of missing values | separate bin, readable | native | native |

In practice, many banks keep a **scorecard as the baseline model** and set it against a more flexible model, the **challenger**: if the gap in performance is small, as here, they keep the scorecard; if it is large and stable, they adopt the challenger **with its safeguards**. This is the logic of **rigorous evaluation** from Volume III: we do not bow to sophistication without having measured it, with its uncertainty.

> ✅ **Key takeaways.**
> - On our data, three candidates rank almost equally well: the **shape of the effects** matters more than the algorithm. The scorecard beats the raw logistic regression (+0.010 of AUC, positive paired interval) because the truth is not linear; it loses nothing against boosting (a gap of 0.002, within the noise).
> - The **ceiling** (the logistic regression with the true shapes) is 0.777: it places the candidates on the scale of what is attainable.
> - A credit model must be **monotonic** when economics demands it: here, monotonicity constraints cost nothing.
> - A score must be **calibrated**: the scorecard is so by construction on its own sample, not necessarily elsewhere.
> - The **reasons for refusal** can be read in the points lost; they explain, they do not prescribe.

> 📒 **Practice.** Workbook, chapter 1: application 1.3, exercises 1.4 and 1.5.


## 1.3 Performance measures: Gini, KS, ROC

A score is judged on four separate questions that are too often confused: **does it rank well** (discrimination: AUC, Gini, KS), **does it announce the right probabilities** (calibration), **does it stay good when the customers change** (stability), and **with what uncertainty** do we know these measures? This section gives each question its tool, with the proofs that let you reread them, then takes a detour through a **real** dataset, so that we do not believe everything always goes as in our simulated data.

### 1.3.1 The ROC curve and the AUC

For a risk threshold $c$, an application is "flagged" if its risk score exceeds $c$. Two rates describe the rule:

- the **true positive rate** (TPR, the *sensitivity*): the share of the **bads** that are flagged;
- the **false positive rate** (FPR): the share of the **goods** that are wrongly flagged.

The **ROC** curve (*receiver operating characteristic*) plots the TPR against the FPR as the threshold runs through all its values. A random score gives the diagonal; a perfect score, a right angle at the top left. The **AUC**, the area under the curve, has a direct probabilistic interpretation that is easier to remember than the area:

$$\text{AUC}=P(S_{\text{bad}}>S_{\text{good}})+\tfrac12\,P(S_{\text{bad}}=S_{\text{good}}),$$

it is the probability that a **bad** drawn at random has a **higher** risk score than a **good** drawn at random. Let us compute it by hand on six applications: three bads (risk scores 0.9, 0.6, 0.4) and three goods (0.7, 0.3, 0.2). There are $3\times3=9$ pairs (one bad, one good); let us count those where the bad has the higher score:

| bad | against 0.7 | against 0.3 | against 0.2 | pairs won |
|---|---|---|---|---|
| 0.9 | yes | yes | yes | 3 |
| 0.6 | no | yes | yes | 2 |
| 0.4 | no | yes | yes | 2 |

Seven pairs out of nine: $\text{AUC}=7/9\approx0.778$.

### 1.3.2 The Gini and the CAP curve

Risk professionals often prefer the **Gini** (or *accuracy ratio*): $\text{Gini}=2\,\text{AUC}-1$. It is 0 for a random score and 1 for a perfect one. In the example, $2\times\frac79-1=\frac59\approx0.556$. Where does this formula come from? From another curve, the **CAP** (*cumulative accuracy profile*), which sorts the applications from the riskiest to the least risky and plots, against the share of the population examined, the share of the bads **captured**.

> 📐 **Proof: Gini = 2·AUC − 1.** Let $\pi$ be the proportion of bads in the population. When we examine the applications whose score exceeds a threshold, the share of the population examined is $x=\pi\,\text{TPR}+(1-\pi)\,\text{FPR}$ and the share of the bads captured is $y=\text{TPR}$. The area under the CAP is therefore
> $$A_{\text{CAP}}=\int \text{TPR}\;d\bigl[\pi\,\text{TPR}+(1-\pi)\,\text{FPR}\bigr]=\pi\int \text{TPR}\,d\text{TPR}+(1-\pi)\int\text{TPR}\,d\text{FPR}=\frac\pi2+(1-\pi)\,\text{AUC}.$$
> The random score has an area of $\frac12$; the perfect score captures all the bads within the first $\pi$ of the population, an area of $1-\frac\pi2$. The **accuracy ratio** is the ratio of two areas: the one between the score under study and the random score, and the one between the perfect score and the random score:
> $$\text{AR}=\frac{A_{\text{CAP}}-\frac12}{(1-\frac\pi2)-\frac12}=\frac{\frac\pi2+(1-\pi)\text{AUC}-\frac12}{\frac{1-\pi}{2}}=\frac{(1-\pi)(\text{AUC}-\frac12)}{\frac{1-\pi}{2}}=2\,\text{AUC}-1.$$
> The result **does not depend on $\pi$**: this is what allows us to compare Ginis from one portfolio to another... subject to the precautions of 1.3.9.

On our data, here are the Gini of the scorecard and the two curves:

```python
from sklearn.metrics import roc_auc_score, roc_curve
auc = roc_auc_score(y_te, r_card)                    # r_card: risk = − score
fpr, tpr, _ = roc_curve(y_te, r_card)
print(f"AUC {auc:.3f}   Gini {2 * auc - 1:.3f}   KS {np.max(tpr - fpr):.3f}")
```
<!--output-->
```text
AUC 0.771   Gini 0.542   KS 0.406
```


![Left, ROC curves of the three candidates on the test set; right, CAP curve of the scorecard: examining the riskiest 10% of applications captures far more than 10% of the bads.](figures/ch01-roc-cap.png)

The CAP curve can be read without an equation: by examining the 10% of applications that the scorecard considers riskiest, we capture **38% of the bads** (a random score would capture 10%); with 20% of the applications, 57%. The three ROC curves are **almost indistinguishable**: in terms of discrimination, the three models of section 1.2 are at a similar level.

### 1.3.3 The KS: the largest gap between goods and bads

The **Kolmogorov–Smirnov** statistic measures the largest vertical distance between the cumulative distribution functions of the scores of the goods and the bads:

$$\text{KS}=\max_c\,\bigl|F_{\text{bad}}(c)-F_{\text{good}}(c)\bigr|=\max_c\,\bigl(\text{TPR}(c)-\text{FPR}(c)\bigr).$$

It is the largest difference that a single threshold can make between the share of bads and the share of goods caught. The point where it is reached is a **natural cutoff** when we have no information on costs. The KS is widely read in banking, because it boils down to one number and one threshold.


![Distributions of the score of the goods and the bads (left) and their cumulative distribution functions (right): the KS is the largest vertical gap.](figures/ch01-ks.png)

### 1.3.4 From the score to the acceptance policy

A ranking measure does not say **where to cut**. The acceptance policy can be read in a table of trade-offs: at each cutoff, what share of applications do we accept, what default rate do we pay among the accepted, and what rate would the declined have had?

```text
 cutoff  share accepted  default, accepted  default, declined
    540          0.9116             0.0417             0.2451
    560          0.7828             0.0312             0.1623
    580          0.5392             0.0202             0.1058
    600          0.2431             0.0154             0.0739
```


A cutoff of 560 points accepts 78% of applications for a default rate of 3.1% among the accepted (against 6.0% without a score) and declines applications that would have had 16% defaults. Going up to 600 points brings the default rate of the accepted down to 1.5%, at the price of **declining three quarters** of the customers. The right cutoff is not a statistical matter: it depends on the **cost of a default** (the loss on the exposure, section 1.5) and on the **gain from a good customer** (the interest), hence on the bank's margin. The AUC does not choose the cutoff; it only says whether the curve of this trade-off is good.

### 1.3.5 The uncertainty of the measure


An AUC is an **estimate** based on 12,000 loans, 716 of them bad (Volume III, section 5.1: it is the number of bads that counts). What is its margin of error? A **bootstrap** (Volume III, section 1.4) resamples the test rows with replacement and recomputes the AUC: the 95% interval for the scorecard is **[0.752, 0.791]**. The uncertainty is almost **two points of AUC** on each side, whereas the gaps between the models of section 1.2 are one point. This is why we compare two models with an **interval of the difference** on **paired** resamples (the same rows for both models), narrower than each interval taken separately.

⚠️ There are three separate sources of uncertainty: the **test sample** (what the bootstrap measures), the **development sample** (another sample would give another scorecard; we measure this by redoing the whole process on resamples of the development set) and the future **drift** of the population. Only the first is easy to quantify, which explains why real-world performance is generally lower than on the test set.

### 1.3.6 Stability: the population changes

A scorecard is used for years. The customers, meanwhile, change: the bank expands toward young people, the economy worsens, a campaign attracts another profile. The **PSI** (*population stability index*, Volume IV, section 4.7) compares the distribution of a feature, or of the score, between the development population and the current population:

$$\text{PSI}=\sum_{j}(p_j^{\text{current}}-p_j^{\text{dev.}})\,\ln\frac{p_j^{\text{current}}}{p_j^{\text{dev.}}}.$$

Common practice sets **benchmarks**: below 0.10, the population is stable; between 0.10 and 0.25, a change to examine; above that, a major change. These are conventions, not laws.

Let us simulate an influx of young borrowers and heavily indebted applications: we draw 6,000 loans from the **test set**, with a higher probability when the customer is under 30 or has a debt ratio above 40%.

```text
              PSI
score       0.129
age         0.246
debt ratio  0.149
observed default: 0.0893   announced PD: 0.0873   AUC: 0.788
```


The PSI of the score exceeds 0.10 and that of age exceeds 0.20: the alarm goes off. And yet the **ranking power holds** (the AUC of 0.788 is at the level of the test set), and the announced probability of default (8.7%) stays close to the observed default rate (8.9%): the scorecard **saw the extra risk coming**, because its features describe the new customers well. What would break the score is a change in the **relationship** between the features and default (the concept drift of Volume IV, section 4.7), which the PSI does not see.

### 1.3.7 Calibration: is the announced probability the right one?

Calibration is checked **risk class by risk class**. Banks group their customers into a few **ratings** (a *master scale*), each with a probability of default attached. Let us cut the test applications into seven ratings by announced PD, and test, for each rating, the hypothesis "the true probability of default is the announced one" with a **binomial test**: under this hypothesis, the number of defaults in a rating with $n$ applications follows a binomial distribution $\mathcal{B}(n,\text{PD})$.

```text
 rating  loans  announced PD  observed default  p-value
      1    648        0.0077            0.0093   0.6484
      2   2373        0.0152            0.0169   0.5019
      3   2958        0.0269            0.0216   0.0780
      4   2628        0.0458            0.0498   0.3269
      5   1647        0.0766            0.0826   0.3542
      6   1200        0.1367            0.1300   0.5285
      7    546        0.3299            0.3352   0.7850
Hosmer-Lemeshow (10 groups, 10 degrees of freedom): 10.50   p-value 0.398
```


The p-values are high (no rating is rejected at the 5% level), and the **Hosmer–Lemeshow** test, which gathers the applications into ten groups and adds up the terms $(O_g-E_g)^2/[E_g(1-E_g/n_g)]$ ($\chi^2$ distribution with 10 degrees of freedom, since the scorecard was not fitted on these applications; we count 8 on the development sample), does not reject calibration either. The scorecard is calibrated **on this sample**. The reach of this test is limited, however, and we are about to see why.

#### The economic cycle ruins the binomial test

The file `macro_default_rates.csv` gives 80 quarters of default rates for a portfolio of 20,000 loans (an assumed number). The average rate is 3.06%. Let us apply the binomial test, quarter by quarter, to the PD "averaged over the cycle":


![Quarterly default rate of a portfolio and (95%) confidence band of the binomial test around the average PD: most quarters fall outside the band.](figures/ch01-binomial-cycle.png)

The test **rejects 65 quarters out of 80**: the confidence band of the binomial test is narrow (± 0.24 point), while the default rate swings between 1.0% and 12.8%. These rejections do not say that the PD is badly estimated: they say that **the test assumes independent defaults**. But the defaults of a portfolio are **correlated through the economic cycle**: a recession hits all borrowers at once. We model this dependence with a **common factor** (the Vasicek model, which we meet again in chapter 4 in the Basel capital formula): with an asset correlation of only 3%, a binomial test at the 5% level wrongly rejects the true PD **in 85% of cases** (simulation of 2,000 portfolios of 20,000 loans, true PD of 3%). The nominal size of the test is blown to pieces.

Two lessons to remember:

- a **through-the-cycle PD** (the average over the years) and a **point-in-time PD** (which follows the economy) answer two different questions; the first serves capital, the second serves provisions (section 1.5);
- the **binomial test** is **too severe** for an aggregate portfolio: validators use variants that build in a correlation (Blochwitz tests, Vasicek tests) or simply tolerance thresholds fixed in advance. The names of the variants differ from one practice to another; the point to remember is the assumed independence.

### 1.3.8 A detour through real data

So as not to conclude on data that we made ourselves, here are the same measures on a **real dataset**: 30,000 credit card holders (UCI source, CC0 license, Yeh and Lien, 2009; 22% default the following month). The features are the credit limit, age, education level, six months of **payment statuses** (`pay_1` to `pay_6`: −2 = no consumption, −1 = paid in full, 0 = minimum payment, 1 to 8 = months of delay), and the amounts billed and paid. The models are trained on 70% and measured on 30%:

```text
                                 AUC   Gini     KS
pay_1 alone (number)           0.694  0.388  0.383
logistic, all numbers          0.728  0.457  0.381
logistic, pay_1 as categories  0.768  0.536  0.424
boosting                       0.791  0.582  0.448
```


The numbers are of a different order from those of our simulated loans (default is almost four times more frequent, the information on recent behavior is direct), and the story is different: the logistic regression that takes `pay_1` as a **number** (from −2 to 8) loses a lot, because the effect is not linear (−2, −1 and 0 are the statuses of good payers, 2 is already a warning); **treating `pay_1` as categories**, as a binned scorecard does, recovers most of the gain, and boosting does a little better still (it also finds interactions). The lesson is that of 1.2: **it is the shapes that matter**, and we discover them by looking at the data; a scorecard is a good way not to miss them.

### 1.3.9 The pitfalls of measurement

- **The AUC says nothing about calibration.** A score that announced twice the true probability everywhere would rank just as well (the order does not change) and be wrong on every price.
- **The AUC ignores costs.** Two scores with the same AUC can be very different in the zone where the decision is made (the riskiest 20% of applications, or the acceptance cutoff).
- **The Gini depends on the population.** A Gini of 55% on one lender's customers is not comparable with a Gini of 45% on a more homogeneous portfolio: with customers who are more alike, ranking is harder. We compare Ginis **only on comparable populations**.
- **The development Gini is optimistic.** It is measured on the sample where the bins were chosen; the honest measure is that of the **test set** (and, better, of a later period).
- **A falling Gini does not always mean an aging model**: it can reflect a change in the acceptance policy (1.1.7).

> ✅ **Key takeaways.**
> - **AUC** = probability that a bad has a higher risk score than a good; **Gini** = 2·AUC − 1 (proved with the CAP curve, independent of the proportion of bads); **KS** = largest gap TPR − FPR.
> - All three measure **discrimination**, not **calibration**, not the **decision**: the cutoff is chosen from a table of trade-offs and from costs.
> - An AUC comes with its **interval** (bootstrap), and two models are compared on **paired** resamples.
> - The **PSI** detects a change in the population; it does not see concept drift.
> - The **binomial test** of calibration assumes independent defaults and wrongly rejects a portfolio exposed to the economic cycle; it must be complemented by variants that take correlation into account.
> - On real data too, **the shapes of the effects** decide the performance: measure, look at the effects, do not assume.

> 📒 **Practice.** Workbook, chapter 1: application 1.4, exercises 1.6 to 1.8.


## 1.4 ➕ WOE/IV and binning of features

> 🧭 **Optional section.** It takes up again, in more detail, the bins and the weight of evidence of section 1.1. You can go on to 1.5 without reading it.

Section 1.1 cut the features into bins "by hand". This section answers the three questions that any reviewer of the scorecard asks: **what is the IV, a very widely used indicator, good for, and what does it really measure? How do we bin without being arbitrary? What pitfalls lie in wait with the WOE?** The common thread is a warning: the WOE and the IV are excellent tools for **reading**, and poor judges of a binning when there are no safeguards.

### 1.4.1 The information a feature brings: the IV

For a feature cut into bins $j=1,\dots,J$, with $g_j=G_j/G$ the share of the goods and $b_j=B_j/B$ the share of the bads in bin $j$, the **information value** (IV) is

$$\text{IV}=\sum_{j=1}^{J}(g_j-b_j)\,\ln\frac{g_j}{b_j}=\sum_{j=1}^J(g_j-b_j)\,\text{WOE}_j.$$

Every term is **positive** (or zero): if $g_j>b_j$, the WOE is positive and so is the difference; if $g_j<b_j$, both are negative. The IV is therefore a sum of positive terms, zero only if the goods and the bads have the **same distribution** over the bins. It has a precise reading:

> 📐 **The IV is a symmetrized divergence.** Let us expand:
> $$\text{IV}=\sum_j g_j\ln\frac{g_j}{b_j}+\sum_j b_j\ln\frac{b_j}{g_j}=\text{KL}(g\,\|\,b)+\text{KL}(b\,\|\,g),$$
> the sum of the two **Kullback–Leibler divergences** between the distribution of the goods and that of the bads. So the IV measures *how well we can tell* the two populations apart with this feature, in both directions.

The conventions of the trade read an IV as follows.

| IV | Usual reading |
|---|---|
| below 0.02 | useless feature |
| 0.02 to 0.1 | weak predictive power |
| 0.1 to 0.3 | medium predictive power |
| 0.3 to 0.5 | strong predictive power |
| above 0.5 | **suspicious**: data leakage is likely |

These thresholds are **practitioners' conventions**, not theoretical results; the last row is the most useful: an IV that is too good is almost always a construction flaw (we provoke one in 1.4.4). Here are the IVs of our ten features, computed on the development sample with the bins of section 1.1:

```text
debt_ratio            0.403
job_tenure            0.258
incidents_12m         0.240
annual_income         0.236
age                   0.145
amount                0.071
housing               0.054
relationship_years    0.051
term_months           0.029
purpose               0.015
```

The debt ratio is by far the most informative (IV 0.40, strong), ahead of job tenure, incidents and income (0.24 to 0.26, medium) and age (0.15); amount, the length of the relationship and housing are weak; term and purpose are on the edge of useless. This order is consistent with the ranges of points in 1.1.6. Features with a very low IV cost nothing to keep, but they make the scorecard heavier: people often remove those below 0.02 or 0.03.

⚠️ The IV is a **univariate** measure: it does not take into account the redundancy between features (income and the debt ratio overlap), which the regression handles afterwards.

### 1.4.2 How many bins? The IV grows with their number

If we refine the binning, the IV can only grow: there are more ways to separate goods and bads. This growth is not all information; it is also **noise** that we learn. To see it, let us cut age into $k$ equal-count bins, then, as a control, a feature of **pure noise** (a Gaussian draw independent of default). For each binning, we measure the IV on the development sample, then the **same quantity** on the test sample, with the WOEs learned on the development sample:

```text
 bins  age dev.  age test  noise dev.  noise test
    3    0.0603    0.0657      0.0001      0.0008
    6    0.1096    0.1268      0.0015     -0.0012
   12    0.1453    0.1594      0.0032     -0.0034
   25    0.1515    0.1617      0.0096     -0.0048
   50    0.1664    0.1712      0.0332     -0.0108
  100    0.1785    0.1725      0.0553     -0.0155
```


Age gains a lot between 3 and 12 bins (0.06 to 0.15) and then levels off: beyond that, the extra bins add almost nothing on the test set. The **noise** feature shows the other side: its development IV climbs to 0.055 with 100 bins although it contains **no information**; on the test set, it falls to zero or becomes negative (no signal). This is what we call **overfitting the binning**. Two rules follow: we do not choose the number of bins by maximizing the development IV, and we always look at the IV **on a control sample**.

### 1.4.3 Merging to make the rate monotonic

Many features have an effect that economics says is **monotonic**: the longer the relationship, the lower the risk. Cutting into equal-count bins nevertheless produces small reversals due to chance: the rate of the third bin exceeds that of the second for no reason. The classic algorithm is **monotonic merging**: we start from $k=10$ equal-count bins and, as long as the default rate is not monotonic, we **merge the two offending neighboring bins whose merger loses the least IV**. Here is the result on the length of the relationship, then on age:

```text
relationship_years
  before: 10 bins, IV 0.054, rate (%) [8.2 6.8 7.2 6.7 6.3 6.  5.5 5.3 4.6 3.5]
  after: 9 bins, IV 0.054, rate (%) [8.2 7.  6.7 6.3 6.  5.5 5.3 4.6 3.5]
age
  before: 10 bins, IV 0.138, rate (%) [13.4  6.3  5.8  5.1  4.9  4.5  4.7  4.1  5.3  6.3]
  after: 5 bins, IV 0.127, rate (%) [13.4  6.3  5.8  5.1  5. ]
```


For the length of the relationship, a single merger (ten bins become nine) is enough and the IV does not move (0.054): the monotonic binning is **free**. For age, on the contrary, merging **forces** monotonicity where the truth is a U: it groups all borrowers aged 39 and over together and makes **the extra risk of the over-65s disappear** (the last bin has a rate of 5.0%, whereas that of the over-65s is 8.7%). The IV falls only a little (from 0.138 to 0.127), which shows that the IV is not enough to judge a binning: the loss is concentrated in a zone with few people, but economically sensitive.

> 🧪 **Monotonicity is an assumption, not a dogma.** We impose it when it has a foundation (more debt, more risk; more income, less risk) and we **refuse** it when we have good reasons to see a U (age) or a step (housing). A scorecard in which every feature is forced to be monotonic is easier to defend, and sometimes less accurate. In both cases: decide before looking at the result, and write down the reason.

The tools that carry out this search automatically (shallow decision trees, merging algorithms with a $\chi^2$ test, optimization by integer programming) give similar binnings. What matters is the safeguard: minimum counts, justified monotonicity, a check on a separate sample.

### 1.4.4 Three pitfalls of the WOE

**Rare bins.** If a bin contains no bads, $b_j=0$ and $\text{WOE}_j=\ln(g_j/0)=+\infty$. Even with a few bads, the WOE is very unstable. We **smooth** it by adding half an observation to each count (this is the choice made in the chapter's code) or by merging the bin with its neighbor. Section 1.1.7 gave a concrete example: the 50 to 60% debt ratio bin of the accepted sample contained only 20 loans and received a WOE of +0.66.

**Informative missing values.** In our data, job tenure is missing for 7% of the loans, and their default rate is 11.9% against 5.5% for the others: the fact of not supplying the information is itself a signal. Keeping it as a **separate bin** ("missing", WOE −0.75) preserves this signal; **imputing** it (with the median, 6.3 years) destroys it:

```text
IV of job tenure, missing values in a separate bin : 0.258
IV after imputation with the median (6.3 years)  : 0.163
```


Imputation loses more than a third of the feature's information (0.26 against 0.16). This holds for the scorecard; a tree-based model also handles missing values natively. What we must avoid is **assuming that a missing value is neutral**.

**Data leakage.** The last pitfall is the most costly: a huge IV. Let us simulate a feature "number of late payments on the loan" that would only be known after origination: it is zero or almost for the goods, a few units for the bads.

```text
IV of the feature "late payments on the loan": 4.64  (suspicion benchmark: 0.5)
```


An IV of 4.6 (more than ten times that of the debt ratio) is not a windfall, it is **an alarm**: a feature of this kind does not exist on the application date. When an IV clearly exceeds 0.5, we do not congratulate the model, we ask **when** the feature becomes known (Volume III, section 1.1).

### 1.4.5 The WOE is a parameterization, not magic

What do we lose by going through the WOEs instead of giving a regression the **bin indicators** (one 0/1 column per bin)? The WOE imposes on each feature **a single** coefficient $\beta_k$ multiplying precomputed values, whereas indicators let the regression adjust each bin freely. Let us compare the two on the test set:

```text
AUC, WOE scorecard           : 0.7712
AUC, bin indicators          : 0.7778
difference (indicators - WOE): +0.0065  [+0.0023, +0.0105]
```


The two approaches are **very close**: the indicators gain 0.007 of AUC, a small but real gap (the paired interval, from +0.002 to +0.011, excludes zero), because the regression can adjust each bin freely instead of bending to a single coefficient per feature. So the WOE is not a gain in accuracy; it makes the model **more readable**: one coefficient per feature, points that add up, the same scale for all the features, and a way to spot aberrant bins at a glance. It also carries a risk that indicators do not have: the WOE is a **target encoding** (Volume III, section 4.1), computed with the labels; if it is computed on all the data before a validation split, it leaks.

> ✅ **Key takeaways.**
> - $\text{WOE}_j=\ln\frac{g_j}{b_j}$ and $\text{IV}=\sum_j(g_j-b_j)\text{WOE}_j=\text{KL}(g\|b)+\text{KL}(b\|g)$: a univariate indicator of separating power, read with **conventional** thresholds, and **suspicious above 0.5**.
> - The development IV **grows with the number of bins**, even for noise: we check it on a separate sample and keep a few readable bins.
> - **Monotonic merging** is free when economics demands monotonicity; it **does damage** when the truth is a U.
> - **Missing values** often form an informative bin; **rare bins** are smoothed or merged; a **huge IV** is a leakage alarm.
> - The WOE is a **convenient parameterization**, not a source of performance: bin indicators do slightly better (+0.007 of AUC).

> 📒 **Practice.** Workbook, chapter 1: application 1.5, exercises 1.9 and 1.10.


## 1.5 ➕ PD, LGD, EAD and expected credit losses (IFRS 9)

> 🧭 **Optional section.** It extends the score toward what accounting requires: an **amount in dollars**, the loss the portfolio should suffer. The example parameters (stage thresholds, scenario weights) are **illustrative**; the IFRS 9 standard is quoted according to our state of knowledge at the time of writing (2026), and its exact requirements are to be checked in the text in force. Nothing here is accounting advice.

A score gives a probability. A bank must set aside **dollars** as provisions. Going from one to the other is a multiplication of three quantities, which we model **separately** because they do not have the same causes: the **probability of default** (PD), the **loss given default** (LGD) and the **exposure at default** (EAD). The **expected credit loss** (ECL) of a loan is

$$\text{ECL}=\text{PD}\times\text{LGD}\times\text{EAD}.$$

For a loan of \$10,000 with a PD of 3%, an LGD of 45% and an EAD of \$10,000, the expected loss is $0.03\times0.45\times10{,}000=135$ dollars. This loss is not a risk, it is a **predictable cost**: the bank covers it through the interest rate and through its provisions. **Risk** proper (the deviation around this average) is the business of capital (chapter 4).


### 1.5.1 The PD: twelve months or a lifetime

Two horizons coexist. The **12-month PD** is the probability of default in the coming year, the one our scorecard gives. The **lifetime PD** is the probability of default before the loan matures, necessarily larger. If the yearly risk is constant and equal to $h$, the probability of **surviving** $t$ years is $(1-h)^t$, hence

$$\text{PD}_{\text{cumulative}}(T)=1-(1-h)^T,\qquad \text{marginal PD of year } t=(1-h)^{t-1}\,h.$$

For $h=3\%$: $1-0.97^3=8.7\%$ over three years, $1-0.97^5=14.1\%$ over five years, with marginal probabilities of default of 3.00%, 2.91%, 2.82%… that decrease a little because fewer survivors remain. The assumption of a constant risk is a simplification: in reality, the risk depends on the age of the loan, on the economy and on the rating, which migrates (section 1.6 gives the "transition matrix" version of the same idea).

> 💡 **Why two PDs?** Because the IFRS 9 standard asks for provisions sometimes over one year, sometimes over the whole lifetime, depending on the state of the loan (1.5.4). The scorecard's 12-month PD is not always enough.

### 1.5.2 The LGD: what is really lost

The LGD is the **share of the exposure that we do not recover** after default: $\text{LGD}=1-\dfrac{\text{discounted recoveries}}{\text{EAD}}$. It depends on the **security** (a personal guarantee, a pledge), on the **recovery process** (costs, delays) and on the timing. The file `recoveries.csv` gives, for 6,000 defaulted loans, the loss actually suffered as a share of the exposure, assumed to be **already discounted** (this is the convention of this chapter); it also gives the recovery time, nineteen and a half months on average, for a dollar recovered in nearly twenty months is worth less than a dollar today (at 6% a year, about \$0.91).

Let us look first at the **distribution**, which is nothing like a bell:


![Distribution of the loss given default: U-shaped (many losses near zero or near total), and very different depending on the security.](figures/ch01-lgd.png)

The mean LGD is 46%. The shape is a **U**: 12% of the loans are fully recovered (zero loss), 9% are hardly recovered at all (loss above 95%), and the rest is spread between the two. The mean by type of security varies widely: **61%** with no security (2,993 loans), **37%** with a pledge (1,155 loans), **27%** with a personal guarantee (1,852 loans).

How do we model a quantity bounded between 0 and 1, with a U shape? Four candidates, compared on 30% of test loans (with security, purpose and amount as features):

- the **overall mean** (the naive baseline);
- **linear regression**, which can go outside $[0,1]$;
- **"fractional" regression**: a binomial GLM with a logit link, applied to the LGD taken as a proportion (Volume II, section 2.2 for the logit link), which stays within $[0,1]$;
- a **two-step model**: the probability of a zero loss (logistic regression), then the mean LGD among the nonzero losses (fractional regression).

```text
                               absolute error    RMSE      R²
overall mean                           0.3063  0.3443 -0.0003
linear regression                      0.2591  0.3047  0.2165
fractional regression                  0.2591  0.3048  0.2163
two steps                              0.2591  0.3048  0.2163
true expected value (ceiling)          0.2577  0.3049  0.2158
```


The three models do **exactly as well as one another** (absolute error 0.259, $R^2=0.216$) and clearly beat the overall mean (0.306, zero $R^2$). The ceiling itself, the true conditional expected value known by construction, is no higher: **what we can predict of an individual loan's LGD is very limited**. The security explains the **mean** of a segment but, within a segment, the losses stay scattered between 0 and 1. The accuracy of an LGD is therefore judged **by segment**, and the individual error matters little for a portfolio provision (where only the mean counts).

⚠️ Three precautions. First, recovery is **slow and censored**: recent defaults have not finished recovering, and their observed LGD is too high (we exclude them, or we project). Next, LGDs are **higher in a crisis** (security worth less, slower recoveries): regulatory approaches ask for a *downturn* LGD, which our file does not allow us to estimate. Finally, linear regression can go outside $[0,1]$ with other features; here, with two categorical features and the amount, it does not, and the difference does not show.

### 1.5.3 The EAD: what will have been lent at the time of default

For an amortizing loan, the exposure on a given date is known (an amortization schedule). For a **revolving credit line** (overdraft, card), the customer can **draw** more before defaulting. We model the exposure at default as

$$\text{EAD}=\text{drawn}+\text{CCF}\times(\text{limit}-\text{drawn}),$$

where the **credit conversion factor** (CCF) is the share of the **undrawn** amount that will be drawn before default. In `revolving_defaults.csv`, we have 8,000 lines that defaulted, with the amount drawn one year before:

```text
            mean_utilization  mean_ccf
quintile 1             0.137     0.495
quintile 2             0.272     0.443
quintile 3             0.383     0.414
quintile 4             0.506     0.357
quintile 5             0.691     0.299
total actual EAD $23.8M; drawn one year before $14.5M; EAD with the mean CCF $23.4M
```


The mean CCF is 0.40: on average, **40% of what was undrawn is drawn before default**. It is higher for **little-used** lines (0.50 in the first quintile of utilization, 0.30 in the last): a customer in difficulty empties their reserve. Using the amount drawn one year before as the EAD would give \$14.5M for \$23.8M actually exposed: the exposure would be **underestimated by 39%**. Applying the mean CCF gives \$23.4M, within 2% of reality; a regression of the CCF on utilization (slope −0.35, $R^2$ of 0.10) is a modest improvement. As with the LGD, the mean is well estimated, the individual detail much less so.

### 1.5.4 IFRS 9: three stages

The **IFRS 9** standard (in force since 2018, according to our state of knowledge; to be checked) replaces provisioning for **incurred** losses with provisioning for **expected** losses. The principle is to sort loans into **three stages**:

| Stage | Situation of the loan | Provision |
|---|---|---|
| **1** | credit risk **not significantly increased** since origination | **12-month** expected loss |
| **2** | credit risk **significantly increased** since origination, no default | **lifetime** expected loss |
| **3** | **actual default** | lifetime expected loss, on a defaulted loan (PD = 1) |

The idea is **forward-looking**: we do not wait for default before setting money aside, we do it as soon as the risk clearly worsens. The standard leaves each institution to define precisely the "significant increase"; it only supplies presumptions (more than 30 days past due generally signals a significant increase, more than 90 days past due a default). Our **example rules**, on the 20,000 loans of `ifrs9_portfolio.csv`, are:

- stage **3**: 90 days past due or more;
- stage **2**: 30 days past due or more, **or** a current PD more than 2.5 times the origination PD, **or** a restructured loan;
- stage **1**: all the others.

```text
         loans   ead_M  ecl_M  coverage_%
stage                                    
1      16607.0  251.65   2.92        1.16
2       2923.0   43.43   1.78        4.09
3        470.0    7.32   2.89       39.48
total  20000.0  302.41   7.59        2.51
```


The portfolio has 16,607 loans in stage 1, 2,923 in stage 2 and 470 in stage 3, for an exposure of \$302M and a **total expected loss of \$7.6M** (2.5% of the exposure). The **coverage** (expected loss divided by exposure) rises sharply from one stage to the next: 1.2% for stage 1, 4.1% for stage 2, 39% for stage 3. Moving from one stage to another is a **threshold effect**: if we provisioned **the whole portfolio over 12 months**, the expected loss would be \$4.1M; **all of it over the lifetime**, \$6.7M, that is, 1.6 times more, for an average residual maturity of 3.7 years. So a loan that tips into stage 2 sees its provision **jump all at once**, which makes the bank's earnings **sensitive to the transfer rules**, a point that regulators and auditors examine closely.

The expected loss of a stage 2 loan is the **sum over the years** of its residual life: probability of default in year $t$ ($(1-h)^{t-1}h$, with $h$ the annual PD), loss given default, and exposure at that date (which falls with amortization), **discounted** at the loan's effective interest rate. The details are in the workbook (application 1.7).

### 1.5.5 Looking ahead: the scenarios

IFRS 9 asks for the expected loss to reflect **forward-looking information**, hence the expected economy and not only yesterday's. Institutions compute the loss under **several macroeconomic scenarios** and take an **average weighted by their probability**. To translate a scenario into a PD, we rely on the historical relationship between the economy and defaults, that of `macro_default_rates.csv`: a regression of the logit of the quarterly default rate on growth, unemployment and the change in housing prices.

```text
const            -5.030
gdp_growth       -0.401
unemployment      0.245
housing_change   -0.063
R² = 0.989
           growth  unemployment  housing  modeled default (%)  weight  ECL ($M)
central       1.4           8.2      0.6                 2.61     0.5      7.59
adverse      -1.0           9.5     -2.5                10.51     0.3     19.89
favorable     2.4           7.4      2.5                 1.29     0.2      5.27
```


The regression explains most of the variations in the logit of the default rate ($R^2=0.99$ on the historical data): one point less of growth multiplies the odds of default by 1.5 (+49%), one more point of unemployment raises them by 28%. The **central** scenario (the average economy of the historical data) gives 2.6% defaults; the **adverse** one (a moderate recession, unemployment at 9.5%, falling housing prices), 10.5%; the **favorable** one, 1.3%. We multiply the PD of each loan by the ratio between the scenario's rate and the central one (the stages stay fixed for simplicity: in reality, an adverse scenario also makes loans **tip** into stage 2).

The expected loss is \$7.6M in the central scenario, \$19.9M in the adverse one (multiplied by 2.6) and \$5.3M in the favorable one. Weighted 50 / 30 / 20%, they give a **weighted expected loss of \$10.8M**, that is, about **43% more than the central one**. One point deserves to be understood: the loss under the **average scenario** (the weighted economy: growth 0.9%, unemployment 8.4%) would be \$9.1M, **less** than the weighted loss of the three scenarios: the loss is a **convex** function of the economy (a bad scenario costs more than a good one gains), so that averaging the economy **underestimates** the average loss by \$1.7M. This is why the standard asks for several scenarios and not one "average" scenario.

Finally, the **sensitivity** of the provision to the PD is almost linear for stages 1 and 2: a PD multiplied by 2 gives \$11.9M (1.6 times the central loss, not 2 times, mainly because stage 3, \$2.9M, is insensitive to the PD) and multiplied by 3, \$16.0M.

⚠️ **Limits.** The scenarios and their weights are **judgments**, which auditors examine; the macro-default relationship is estimated on 80 quarters of **a single portfolio**; the PDs of `ifrs9_portfolio.csv` are assumed to be already "point in time"; the LGD of this file is not a downturn LGD.

> ✅ **Key takeaways.**
> - $\text{ECL}=\text{PD}\times\text{LGD}\times\text{EAD}$: three quantities modeled separately. The expected loss is a **predictable cost**, not a risk.
> - **PD**: over 12 months or over the lifetime ($1-(1-h)^T$ if the risk is constant). **LGD**: U-shaped, closely tied to the security, **hard to predict individually** (the three models tested have the same $R^2$ of 0.22, ceiling included) but well estimated by segment. **EAD**: the CCF captures the share drawn before default (0.40 on average); ignoring future draws underestimates the exposure by 39%.
> - **IFRS 9**: stage 1 (12 months), stage 2 (lifetime, after a significant increase in risk), stage 3 (default). Moving from 1 to 2 multiplies the provision (by 1.6 on average here).
> - Weighted **scenarios** replace an average scenario: the loss is **convex** in the economy, and averaging the economy underestimates the loss.

> 📒 **Practice.** Workbook, chapter 1: applications 1.6 and 1.7, exercises 1.11 and 1.12.


## 1.6 ➕ Rating migration and transition matrices

> 🧭 **Optional section.** It studies the **dynamics** of risk: a rating is not frozen, it goes up and down, and the probability that a borrower defaults within five years depends on this path.

Banks and rating agencies place borrowers on a **rating scale** (here from 1, the best, to 7, the riskiest) and follow how they evolve each year. The table of the probabilities of moving from one rating to another is the **transition matrix**. It serves three purposes: estimating the probability of default **over several years** (1.6.4), anticipating the **deterioration** of a portfolio (it is one of the engines behind the IFRS 9 stages of section 1.5), and simulating stress scenarios. This section estimates it on ten years of ratings, compares it with the **programmed truth**, and shows why an "average" matrix misleads in a crisis.


### 1.6.1 What is a transition matrix?

Let $X_t$ be the rating of a borrower at the end of year $t$, in $\{1,\dots,7\}$, plus the **default** state (coded 8). The annual transition matrix $P$ has the entries $P_{ij}=P(X_{t+1}=j\mid X_t=i)$: each **row** is a probability distribution (it sums to 1). Two properties give it its structure:

- **default is absorbing**: a borrower in default stays there ($P_{88}=1$); the full matrix is therefore of size $8\times8$, and we estimate its first 7 rows;
- ratings move **little**: the **diagonal** dominates (most often, the rating stays the same), and moves to a neighboring rating are far more frequent than jumps of several notches.

The last column is the **one-year probability of default** of each rating: this is the link with everything that came before. Here is the **true** matrix used to simulate the data (a "neutral" year, with no economic shock):

```text
             1     2     3     4     5     6     7  default
rating 1  91.5   7.0   1.0   0.3   0.1   0.0   0.0      0.1
rating 2   4.0  88.0   6.0   1.2   0.4   0.2   0.1      0.1
rating 3   0.5   6.0  86.0   5.5   1.2   0.4   0.2      0.2
rating 4   0.2   1.0   7.0  83.0   6.2   1.5   0.6      0.5
rating 5   0.1   0.3   1.2   7.5  80.0   7.0   2.2      1.7
rating 6   0.0   0.2   0.4   1.5   8.0  76.0   8.0      5.9
rating 7   0.0   0.0   0.2   0.5   2.0   9.0  60.0     28.3
```

How to read it: a borrower rated 4 has an 83.0% chance of staying at 4, 7.0% of moving to 3 (an improvement), 6.2% of moving to 5, and a **0.5% chance of defaulting within the year**. Rating 7, the riskiest, defaults in more than one case out of four (28.3%).

### 1.6.2 Estimating by cohorts

The simplest estimation is called the **cohort method**: for each starting rating $i$, we count, among the borrowers rated $i$ at the start of the year, how many end up in state $j$ at the end of the year, and we divide:

$$\widehat P_{ij}=\frac{N_{ij}}{N_{i\cdot}}.$$

This is the maximum likelihood estimator of a multinomial model, independently for each row. One practical question remains: what do we do with borrowers **whose rating is withdrawn** (exit from the portfolio, early repayment, loss of contact)? We count them separately and **remove them from the denominator** for the year: the assumption is that their exit tells us nothing about their risk, and it is only an assumption (it is true in our data, where 4% leave each year at random; it is often false in reality, where people leave more readily when all is well, or when all is going very badly).

Here are the transition counts of the panel (5,000 borrowers followed for up to ten years, 39,102 "borrower-year" observations), before the division:

```text
          withdrawn     1     2     3     4     5     6    7  default
rating 1         96  2150   205    29     1     2     0    0        1
rating 2        280   254  5669   447    91    31    16    6        6
rating 3        404    55   605  8401   625   174    46   26       23
rating 4        390    26    91   653  7770   650   163   75       55
rating 5        215     2     8    56   416  4179   439  141      109
rating 6        115     0     5     3    44   174  1977  279      186
rating 7         37     0     0     0     5    20    87  702      387
```

The counts are very uneven: 10,359 borrower-years for rating 3, 1,238 for rating 7. Rare transitions (a jump from rating 1 to rating 5) rest on a few cases or none, hence the importance of **uncertainty**. To measure it, we resample the **borrowers** (not the rows: the years of a single borrower are not independent): this is a cluster bootstrap.


```text
          true PD (%)  estimated PD (%)  CI low  CI high
rating 1          0.1              0.04    0.00     0.13
rating 2          0.1              0.09    0.03     0.19
rating 3          0.2              0.23    0.15     0.33
rating 4          0.5              0.58    0.44     0.73
rating 5          1.7              2.04    1.65     2.45
rating 6          5.9              6.97    6.14     8.00
rating 7         28.3             32.22   29.59    34.71
```


The estimated probability of default is **systematically higher** than the true one for the risky ratings (7.0% against 5.9% for rating 6, 32.2% against 28.3% for rating 7), and the true value falls outside the confidence interval for two ratings out of seven (6 and 7): this is not a flaw of the estimator but a **revelation**. The true matrix describes a neutral year; but the panel contains ten years, **two of them in recession**, which increase the downgrades. The estimated matrix is therefore an **average over the cycle**, darker than a neutral year. Let us see it.


![Left, transition matrix estimated by cohorts; right, its difference from the true matrix of a neutral year: the diagonal is weaker and the downgrades stronger.](figures/ch01-migration.png)

### 1.6.3 The economy distorts the matrix

Let us separate the years. The default rate of the whole panel and the share of **downgraded** borrowers (end rating worse than the start rating) vary widely:

```text
year                 0        1        2        3        4        5        6        7        8        9
borrowers      5000.00  4755.00  4517.00  4268.00  4041.00  3814.00  3527.00  3260.00  3046.00  2874.00
default_pct       1.10     1.07     1.44     1.34     1.76     3.64     4.17     2.39     1.77     1.74
downgrade_pct     7.42     7.00     8.10     9.98    12.00    19.87    19.14    11.60     7.78     6.40
```


Years 5 and 6 stand out: the default rate goes from 1.1–1.8% in ordinary years to 3.6–4.2%, and the share of downgrades from 6–12% to nearly 20%. Let us compare the matrices estimated on **two sub-periods**: the calm years (0 to 3, 8 and 9) and the recession (5 and 6).

```text
          calm PD (%)  recession PD (%)  calm defaults  recession defaults  ratio
rating 1         0.07              0.00              1                   0   0.00
rating 2         0.08              0.08              3                   1   1.04
rating 3         0.13              0.49              8                   9   3.85
rating 4         0.45              1.11             28                  18   2.46
rating 5         1.39              4.71             46                  49   3.38
rating 6         4.95             14.07             79                  76   2.84
rating 7        24.49             51.55            167                 133   2.11
```


For the ratings in the middle of the scale (3 to 6), the **probability of default is multiplied by 2.5 to 3.9** in recession: for rating 5, from 1.4% to 4.7%. For the first two ratings, defaults are so rare (zero to three per sub-period) that the ratio is meaningless: this is the limit of any estimation of rare transitions. For rating 7, the ratio is only 2.1: a PD that is already high (24.5% in calm times) cannot be multiplied by more than about 4. The factor programmed in the simulator, which multiplies the raw probabilities of downgrade by $e^{0.6\,\Delta z}\approx2.75$ before renormalization, gives the same order of magnitude.

> 💡 **"Through the cycle" or "point in time"?** The average matrix (1.6.2) suits a long horizon and capital, which must survive a crisis. The matrix of a given year (or of a state of the economy) suits provisions (section 1.5), which must reflect the current situation and the outlook. Using the average for provisioning **underestimates** the loss of a recession and **overestimates** that of an expansion. This is why institutions estimate matrices **conditional** on an economic indicator, which we do here in the simplest way: one matrix per regime.

### 1.6.4 The probability of default over several years

The strength of a matrix is that it gives the PD at an **$n$-year horizon**. If the next rating depends only on the current one (the Markov property) and if the matrix is the same every year (homogeneity), the $n$-year matrix is the $n$-th power of the annual matrix: $P^{(n)}=P^n$. With default absorbing, the last column of $P^n$ is the **cumulative probability of default** at $n$ years for each starting rating.

```python
M_abs = np.vstack([M_hat, np.r_[np.zeros(7), 1.0]])       # adds the row "default → default": the state is absorbing
PD_5 = np.linalg.matrix_power(M_abs, 5)[:7, 7]             # cumulative default at 5 years, rating by rating
print((100 * PD_5).round(1))
```
<!--output-->
```text
[ 0.4  1.2  2.7  6.5 17.  39.3 76.5]
```

At 5 years, rating 1 has a cumulative risk of 0.4% and rating 7 one of 76.5%: three borrowers out of four default within five years. Let us compare this prediction with what we actually observe by following the **initial cohort** (the 5,000 borrowers of year 0, followed over five years, with withdrawals treated as exits without default), and with the true value $P^5$ of the neutral matrix:

```text
          estimated matrix (%)  true matrix (%)  observed cohort 0 (%)
rating 1                   0.4              0.6                    0.5
rating 2                   1.2              1.0                    0.8
rating 3                   2.7              2.0                    1.1
rating 4                   6.5              5.0                    5.2
rating 5                  17.0             13.3                   10.8
rating 6                  39.3             31.7                   28.1
rating 7                  76.5             69.5                   63.0
```


![Cumulative probability of default by horizon, for four starting ratings: the matrix estimated over ten years (solid line) is darker than the neutral matrix (dashes), and the gap widens with the horizon, except for rating 7, where both curves level off.](figures/ch01-cumulative-pd.png)

There are three things to read here. **First**, the cumulative PD grows **faster than in proportion** to the number of years for **good** ratings (rating 3: 2.7% at 5 years for 0.23% at one year, that is, twelve times more for five times as long), because these borrowers first migrate to riskier ratings before defaulting; it **flattens out** for very bad ratings (saturation). **Second**, the estimated matrix gives higher 5-year PDs than the neutral matrix from rating 2 on (rating 5: 17.0% against 13.3%), since it includes the recession: errors **accumulate** with the horizon. **Third**, the year 0 cohort, which goes through years 0 to 4, hence **before** the recession, sees fewer defaults than both matrices for five ratings out of seven (rating 5: 10.8%): the average annual matrix is neither the past cohort nor the one to come. The gap is not a calculation error: it is the difference between **the average of the cycle** and **one particular piece of the cycle**.

### 1.6.5 The assumptions: Markov, homogeneity

The calculation $P^n$ assumes two things, which we **test** before relying on it.

**The Markov property**: tomorrow's rating depends only on today's, not on the path taken. In reality, there is often a **momentum** effect: a recently downgraded borrower is more likely to be downgraded again than one that has remained stable. Let us test it on the borrowers rated 4: are they riskier if they come from **higher up** (they were downgraded), from **lower down** (they improved) or if they were already at 4 the year before?

```text
col_0                      better  default  downgraded  unchanged  withdrawn
origin                                                                      
came from a better rating     7.1      0.4         9.2       80.7        2.6
came from a worse rating      8.7      0.9         9.6       77.5        3.3
was already 4                 7.7      0.6         9.5       78.1        4.2
chi-square test of independence: p = 0.49
```


The distributions of outcomes are **similar** whatever the origin (the probability of a downgrade stays around 9 to 10%, that of default below 1%) and the test of independence gives $p=0.49$: we **detect no momentum effect**, which is consistent with the truth, since our data were simulated with Markov transitions. On real data, this test often concludes the opposite, and the model is then enriched (the state becomes the rating **and** the previous rating, or the time spent in the rating).

**Homogeneity over time**, on the other hand, is plainly **false** here: we have just seen that two years out of ten multiply defaults by about three. A formal homogeneity test compares the matrices of two periods (a chi-square comparison row by row); it rejects massively for the ratings in the middle of the scale. The practical consequence: the power $P^n$ of an average matrix is an **approximation**, valid on average over a cycle and misleading on the day of a crisis.

### 1.6.6 A word on continuous time

One year is an arbitrary step: we would like the transition probability over six months, or over eighteen. The **continuous-time** model describes the transitions with a **generator** $Q$ (instantaneous rates of moving from one rating to another) such that $P(t)=e^{tQ}$. We obtain it formally with the **matrix logarithm** $Q=\ln P$, which we can compute on the estimated matrix:

```text
negative off-diagonal entries: 7  (the lowest: -0.001)
[[-0.107  0.097  0.01  -0.001]
 [ 0.044 -0.145  0.079  0.013]
 [ 0.005  0.071 -0.176  0.074]]
```


The logarithm of the estimated matrix contains 7 **negative rates** (very small: −0.001 at the lowest, in the rarest transitions), which makes no sense for a rate of transition. An annual matrix is called **embeddable** when a valid generator exists; the estimated one is not. We then **regularize** it (we replace the negative rates with zero and readjust the diagonal) or we estimate the generator directly from the time spent in each rating, which is another method (the duration estimator, in continuous time). Remember the precaution: **the square root of a transition matrix is not always a transition matrix, nor is its logarithm always a valid generator**.

> ✅ **Key takeaways.**
> - A **transition matrix** is a stochastic matrix whose last column is the one-year PD; default is **absorbing**. The **cohort** estimator is a simple ratio of counts; its uncertainty is measured with a bootstrap **by borrower**.
> - **Rare transitions** are poorly estimated; the extreme ratings have few observations.
> - The economy **distorts** the matrix: in recession, the PD of the middle ratings is multiplied by 2.5 to 3.9 in our data. An average matrix serves capital, a conditional matrix serves provisions.
> - The $n$-year PD is the last column of $P^n$, under the assumptions of **Markov** and **homogeneity**, which we test: here, no momentum effect, but strong heterogeneity over time.
> - The logarithm of an estimated matrix is not always a valid generator.

> 📒 **Practice.** Workbook, chapter 1: application 1.8, exercises 1.13 and 1.14.


## Chapter 1 summary

You can now:

- **frame** a credit score: population, definition of default, observation and performance windows, samples, and the safeguard against data leakage (keep only what is known on the application date);
- **build a scorecard**: cut into bins, compute the **WOEs** (by hand on an example), estimate a logistic regression, write the result in **points** with a base score and a PDO, read a scorecard and explain a refusal by its **reasons**;
- **measure the effect of declined applications**: a scorecard built only on accepted applicants announces 4.4% defaults when the population that applies has 6.0%;
- **compare** a scorecard, a raw logistic regression and monotonic boosting on a test sample, with paired intervals, and understand **why** (the shape of the effects, revealed by the programmed truth);
- **measure** a score: AUC, **Gini = 2·AUC − 1** (proved with the CAP curve), **KS**, table of cutoffs, bootstrap interval, **PSI**, calibration by rating (binomial test, Hosmer–Lemeshow) and its limits when the economic cycle correlates defaults;
- (optionally) **judge a binning**: IV (a symmetrized Kullback–Leibler divergence), monotonic merging, rare bins, informative missing values, suspicious IV;
- (optionally) **put a figure on an expected loss**: 12-month and lifetime PD, LGD (U-shaped, hard to predict individually), CCF and EAD, **three IFRS 9 stages**, weighted macroeconomic scenarios and the convexity effect;
- (optionally) **estimate a migration matrix**, see the economy distort it, compute a PD over several years with a matrix power, **test** Markov and note the limits of homogeneity and of continuous time.

The chapter put numbers on ideas that often remain slogans:

| Question | What we measured |
|---|---|
| Performance of the scorecard (test set) | AUC 0.771 [0.752, 0.791], Gini 0.542, KS 0.406 |
| Scorecard against raw logistic regression | +0.010 of AUC, paired interval [+0.001, +0.018] |
| Scorecard against monotonic boosting | −0.002 of AUC, within the noise; ceiling (true shapes): 0.777 |
| Acceptance policy at 560 points | 78% of applications accepted, 3.1% defaults among the accepted |
| Scorecard built on accepted applicants only | AUC 0.716 instead of 0.771; announced PD 4.4% for an actual 6.0% |
| Influx of young borrowers | PSI of the score 0.129, of age 0.246; the scorecard stays calibrated (8.7% announced, 8.9% observed) |
| Binomial test, 80 quarters | 65 rejections; with an asset correlation of 3%, it wrongly rejects 85% of the time |
| Real dataset (credit card) | AUC 0.728 (all numbers), 0.768 (status as categories), 0.791 (boosting) |
| IV of a noise feature | 0.055 on development, −0.016 on test (100 bins) |
| Job tenure | IV 0.258 with missing values in a separate bin, 0.163 after imputation |
| LGD | mean 46% (61% with no security, 27% with a personal guarantee); $R^2$ of 0.22, ceiling included |
| EAD of a revolving line | mean CCF 0.40; EAD underestimated by 39% if we ignore future draws |
| IFRS 9 expected loss | \$7.6M (2.5% of \$302M); \$10.8M when weighting three scenarios, 43% more |
| Migration in recession | PD of the middle ratings multiplied by 2.5 to 3.9 |
| 5-year PD of rating 5 | 17.0% (estimated matrix), 13.3% (neutral matrix), 10.8% (cohort observed before the recession) |

The common thread of the chapter fits in one sentence: **a credit score is odds written in points, and its value is measured with indicators that answer different questions** (does it rank well, is it calibrated, is it stable, with what uncertainty). Each time we compared models, sophistication brought less than the **shape of the effects** and the **quality of the data**; each time we translated a score into dollars, the assumption about the economy weighed more than the model.

> 🧭 **In practice: a checklist for a credit score.**
> 1. The population, the definition of default and the windows are written down (1.1.2).
> 2. No feature is later than the application date; no IV is abnormally high (1.4.4).
> 3. The bins hold enough people, are justified, and are monotonic when economics demands it (1.1.3, 1.4.3).
> 4. Declined applications are discussed: is the sample representative of the applicants (1.1.7)?
> 5. Gini, KS and AUC are given **with their interval**, on a test sample (1.3.5).
> 6. Calibration is checked by rating, with a test that takes correlation into account (1.3.7).
> 7. Stability is monitored (PSI of the score and of the features, 1.3.6).
> 8. The reasons for refusal can be read from the scorecard (1.2.6).
> 9. The PD feeds an expected loss with documented LGD, EAD and scenarios (1.5).

The next chapter changes trade, not logic: **insurance**. A mutual insurer does not lend, it **promises** to pay claims; its risk is the **frequency** and the **cost** of these claims, which we model separately and turn into a **price** (a tariff) and into **reserves**, a path parallel to that of the PD, the LGD and the EAD.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.8 (full scorecard, reject inference, model comparison, performance and stability, WOE and monotonic merging, LGD and CCF, IFRS 9 expected loss, migration matrix) and exercises 1.1 to 1.14.
