# Introduction: from description to modeling

> "All models are wrong, but some are useful."
> — George Box

## Where Volume I left us

Volume I gave you the basic moves: **calculating** (mathematics), **reasoning under uncertainty** (probability), **drawing honest conclusions from a sample** (statistics), **coding** (Python, R), **querying data** (SQL) and **working cleanly** (Git, notebooks, a reproducible project).

By the end of that volume, you could answer questions such as "Are the orders of customers who come from social media smaller than those placed in the shop?" (a Welch test), or "Does each day of delay lower satisfaction, and by how much?" (a slope, with its confidence interval). These are questions with **one or two variables**.

Real life asks others:

- "**All else being equal**, how much does the acquisition channel change a customer's average order value, once we take their age into account?"
- "What is the **probability** that a customer buys again within twelve months, given their profile?"
- "What will my **sales** be over the next twelve months?"
- "**How long** does a customer stay, knowing that some of them are still here today, so that their duration is unknown?"

To answer, comparing means is no longer enough. We need a **model**: a simplified mathematical description of the mechanism that produced the data, simple enough to be understood, rich enough to be useful. This volume is about building, evaluating and honestly interpreting such models.

> 💡 **Intuition.** A model is a **map**. A map is useful *because it simplifies*: a map at 1:1 scale would be unusable. But a map that forgets a river will land you in the water. The modeler's whole craft comes down to two questions: *what are we allowed to simplify?* and *how do we check that we have not forgotten the river?*

## Who is this volume for?

For readers who have read Volume I, or who have an equivalent background: basic linear algebra (matrix products, eigenvalues), derivatives, the common probability distributions, confidence intervals and tests, and a little Python. Each time a result from Volume I is used, we say so ("Volume I, section 3.4"), so that you can go back and reread it.

| What you need to know | Where to review it in Volume I |
|---|---|
| Matrix product, inverse, eigenvalues and eigenvectors, SVD | section 1.1 |
| Derivatives, gradient, gradient descent | sections 1.2 and 1.3 |
| Common distributions, expected value, variance, covariance | sections 2.2 and 2.3 |
| Law of large numbers, central limit theorem | section 2.4 |
| Estimation, maximum likelihood | section 3.2 |
| Confidence intervals, bootstrap | section 3.3 |
| Tests, p-values, multiple testing | sections 3.4 and 3.5 |
| pandas, charts | sections 4.4 and 4.5 |

> 🧭 **The extra chapters.** Chapters 7 (causal inference), 8 (design of experiments) and 9 (spatial statistics), along with every section marked ➕, are **optional**. You can read the volume without them. They are there for those who want to go further.

## The map of the volume

The volume has six main chapters, which form three blocks, and three optional extra chapters. Each chapter has its counterpart in the volume's **Exercises and Applications Workbook** (see below).

```text
 BLOCK A                             BLOCK B                             BLOCK C
 relating variables                  structures in the data              uncertainty
 ────────────────────────────────    ────────────────────────────────    ──────────────────────
 Chapter 1: Linear Regression        Chapter 3: Multivariate             Chapter 6: Bayesian
    (continuous response)               Analysis (many variables,           Statistics and
       │                                no response to predict)             Simulation
       ▼
 Chapter 2: Generalized              Chapter 4: Time Series
    Linear Models (binary, count        (observations ordered in time)
    or positive response)
                                     Chapter 5: Survival Analysis
                                        (durations, with censoring)

 ➕ Optional: Chapter 7: Causal Inference
             Chapter 8: Design of Experiments
             Chapter 9: Spatial Statistics

 Workbook: the volume project (a complete modeling study) and the self-assessment
```

| Chapter | Central question | You will be able to… |
|---|---|---|
| **1. Linear regression** | How do we explain a continuous quantity by other variables? | estimate, interpret, test and check a linear model |
| **2. Generalized linear models** | What if the response is a yes/no, a count, a strictly positive amount? | choose a distribution and a link, fit and diagnose a GLM |
| **3. Multivariate analysis** | How do we summarize and group dozens of variables? | reduce the dimension (PCA, factor analysis) and segment (clustering) |
| **4. Time series** | How do we model and forecast what changes over time? | decompose, fit a seasonal ARIMA and evaluate forecasts |
| **5. Survival analysis** | How do we handle durations when some are not over yet? | estimate survival curves and measure the effect of variables on the hazard |
| **6. Bayesian statistics** | How do we express the uncertainty about a parameter with a probability distribution? | reason the Bayesian way and write an MCMC sampler |
| **Workbook: project** | Can we put it all together? | carry out a complete study: GLM, time series, survival |

## Five ideas that run through the whole volume

Before we start, here are five ideas that run through every chapter. They are worth more than any formula.

1. **A model = a "signal" part + a "noise" part.** Each chapter offers a different way, but always an explicit one, of saying which part is signal and what the noise looks like.
2. **To estimate is to choose the parameters that make the data most plausible.** Almost all the models in this volume (regression, GLM, ARIMA, survival) are fitted by **maximum likelihood** (Volume I, section 3.2); linear regression is its simplest special case, and the Bayesian approach is its extension.
3. **A model is evaluated on data it has not seen.** Measuring the quality of a model on the data used to fit it is paying yourself a compliment. Out-of-sample validation, cross-validation, backtesting for time series: the same principle in three forms.
4. **Assumptions are checked.** Every model assumes something (linearity, independence, stationarity, proportional hazards…). Every chapter contains **diagnostics**, that is, ways of looking at whether the assumption holds.
5. **Association is not causation.** A predictive model describes how the variables vary together; it does not say what would happen if we intervened. The difference is subtle and essential: it is the subject of chapter 7, and it is pointed out every time it matters.

## How to work with this volume

### A book, and its workbook

This volume is made of **two books that go together**:

- **the book** (the one you are reading) explains the ideas: intuition, an example worked by hand, a proof when it sheds light, pitfalls, a summary;
- **the Exercises and Applications Workbook** contains everything you practice on: solved exercises, guided applications on data, and the project that closes the volume, with its self-assessment.

The book points to the workbook with a line at the end of the relevant sections:

> 📒 **Practice.** Workbook, chapter 1: application 1.1, exercises 1.1 to 1.4.

Read the section in the book first; then, if you want the idea to stick, move on to the workbook. You can also read the book on its own: nothing that is essential to understanding has been moved out.

### The rhythm of a section

For each concept: an **intuition**, a **tiny example worked by hand**, the **proof** when it sheds light, the **pitfalls**, then a **summary**. The callouts have fixed symbols:

| Callout | Role |
|---|---|
| 💡 **Intuition** | the idea in everyday language |
| 📐 **Proof** | the rigorous reasoning (you can skip it on a first reading) |
| ⚠️ **Pitfall** | the classic mistake and how to avoid it |
| 🧪 **Experiment / remark** | a simulation or a comment |
| ✅ **Key takeaways** | the summary of the section |
| 🧭 **Guide** | a reading guide, or an optional section |
| 📒 **Practice** | the pointer to the exercises and applications in the workbook |

### The code in this book

This is not a programming book: code appears only when it helps you understand, for example a short call that shows how to ask a library for a model. Formulas, proofs and algorithms are explained in mathematics and in plain English. The figures, simulations and numerical checks are indeed produced by code, but that code is **hidden** in the sources: it is run every time the book is built, so that **every figure quoted is reproducible**. The full versions are in the workbook and in the book's repository.

### Simulated data

One important feature of this volume: **the data are simulated**. This is a deliberate choice. When we simulate, we know the **truth** (the true coefficients, the true shape of the seasonality…), which lets us check that the method recovers it, or understand why it recovers it poorly. At the end of each important study, we reveal what had been programmed. In real life, you never get that chance: this is precisely why you should train here. When we use real data (some datasets that ship with the libraries), we say so.

> ⚠️ **Simulated does not mean easy.** A simulated dataset is *cleaner* than reality: no values typed in wrong, no variables forgotten by the people who collected the data. When you apply these methods to real datasets, expect some extra work for cleaning and checking (Volume I, workbook, volume project, step 1).


# The data and the environment of the volume

## One shop, ten years of business

In Volume I, we observed the shop over one year. Here, we follow **ten years of business**: a store opened in 2016, a website, then a presence on social media. The owner has grown her business, lived through a sudden stop in the spring of 2020, and launched a **welcome offer** assigned at random to new customers.

Three datasets, supplied in the `data/` folder, serve almost every chapter. They are produced by the script `build/shop_data2.py` with fixed seeds: you will get exactly the same figures as in the book.

| File | Contents | Rows | Used mainly in |
|---|---|---|---|
| `customers.csv` | one customer per row: age, city, acquisition channel, welcome offer, orders, average order value, spend, repurchase, tenure | 2,000 | chapters 1, 2, 5, 6, 7 |
| `satisfaction_survey.csv` | eight satisfaction questions (ratings from 1 to 5) for the customers who answered | 1,212 | chapter 3 |
| `monthly_sales.csv` | revenue and number of orders per month, 2016 to 2025 | 120 | chapter 4 |

No value is missing in the three files. To load them with pandas (Volume I, section 4.4), one line is enough:

```python
import pandas as pd
customers = pd.read_csv("data/customers.csv", parse_dates=["signup_date"])
print(customers.shape)
```
<!--output-->
```text
(2000, 12)
```


### The customer table

Here are the variables of `customers.csv`, with their statistical type, because the type is what will decide the model (chapters 1 and 2):

| Variable | Type | Meaning |
|---|---|---|
| `age` | quantitative | age at signup (18 to 75) |
| `city` | categorical, nominal | "City A" to "City E", or "Another city" |
| `acquisition_channel` | categorical, nominal | channel through which the customer arrived: `Shop` (the store), `Website` or `Social` (social media) |
| `signup_date` | date | between January 2019 and June 2025 |
| `welcome_offer` | binary (0/1) | 1 if the customer received a welcome offer; **assigned at random** |
| `orders_per_year` | count (0, 1, 2…) | number of orders over the year |
| `average_order` | quantitative ≥ 0 | average amount of an order in \$ (0 if there is no order) |
| `annual_spend` | quantitative ≥ 0 | total spend over the year in \$: many zeros, very skewed |
| `repurchase_12m` | binary (0/1) | did the customer buy again within twelve months? |
| `tenure_months` | quantitative, positive | length of the relationship, in months, **until departure or until the end of observation** |
| `churn` | binary (0/1) | 1: the departure was observed; 0: no departure observed (the customer is still here on 2025-12-31, or was lost to follow-up before that), so the duration is **censored** |

This last pair of columns, `tenure_months` and `churn`, deserves a moment. A customer who signed up in late June 2024 and is still active at the end of 2025 has a tenure of *at least* eighteen months, but we do not know how long it will be in the end. Ignoring these customers, or treating them as if they had left, would distort any analysis: this is the subject of chapter 5.


A few observations will guide the choice of models:

- **13% of customers placed no order at all**: annual spend therefore contains many exact zeros;
- annual spend is very skewed: its mean (\$247) is well above its median (\$156.50), like the amounts in Volume I;
- **slightly more than half of the tenures (1,023 out of 2,000) are censored**: these customers are still here, or were lost to follow-up before the end (section 5.1), and their final tenure is unknown; 977 departures were observed;
- about one customer in two (50.9%) bought again within twelve months;
- 816 customers arrived through social media, 680 through the website and 504 through the store.

The welcome offer is the most precious variable in the dataset when it comes to **causation**: it was assigned by a random draw (a coin flipped for each new customer), so it is, by construction, independent of age, city and everything else. The draw did balance the groups:


| `welcome_offer` | customers | mean age | share of "Social" | share of "City E" |
|---|---:|---:|---:|---:|
| 0 | 985 | 36.1 | 40.3% | 30.3% |
| 1 | 1,015 | 35.4 | 41.3% | 31.7% |

The two groups look alike: this is exactly what randomization promises (we will come back to it in chapter 7).

### The satisfaction survey

Six customers out of ten (1,212 out of 2,000) answered eight questions, rated from 1 (very dissatisfied) to 5 (very satisfied). The first four are about the **products** (quality, finish, authenticity, value for money); the next four about the **service** (delivery times, packaging, customer relations, ease of returns). This structure is hidden in the data; the factor analysis of chapter 3 will recover it.


The means of the eight ratings are all close to 3.5 (between 3.51 and 3.64). But the questions on the same theme are clearly more correlated with one another (0.42 on average for the products, 0.48 for the service) than with a question from the other theme (0.12 on average between the product questions and question 5, on service): two "blocks" take shape, without our having to say so.

### The monthly sales

`monthly_sales.csv` gives, for each of the 120 months from January 2016 to December 2025, the revenue (`revenue`, in \$), the number of orders, a promotion indicator (`promo`) and an indicator of the business shutdown (`covid`, March to June 2020).


Yearly revenue goes from \$12,658 in 2016 to \$27,630 in 2025: strong growth, interrupted in 2020 (\$15,680 that year, against \$16,828 in 2019) and marked by a pause in 2023. We will decompose this series (trend, seasonality, noise) in chapter 4.

> 📦 **The figures of Volume I and these ones are not the same, and that is normal.** In Volume I, we had a sample of 400 orders from the year 2025. Here, `monthly_sales.csv` gives the revenue over ten years: the year 2025 is of the same order of magnitude as the \$24,098 observed in Volume I, but the two datasets are independent. Do not try to match them row by row.

## The working environment

This volume uses the same tools as Volume I (Python, R, a terminal), with a few more libraries. If you followed chapter 6 of Volume I, you know how to create a virtual environment; here are the commands (not run here: they install packages on *your* machine).

```bash
python -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install numpy pandas scipy matplotlib seaborn statsmodels scikit-learn lifelines arch
```

What each new library is for:

| Library | What it does | Chapters |
|---|---|---|
| `statsmodels` | regression, GLM, time series, survival, tests: the reference statistical library in Python | 1, 2, 4 to 8 |
| `scikit-learn` | dimension reduction, clustering, regularization, cross-validation | 1, 2, 3, 7 |
| `lifelines` | survival analysis (only a few functions in this book) | 5 |
| `arch` | GARCH models | 4 |

For R readers, the packages `lme4`, `mgcv`, `survival`, `cmprsk` and `forecast` are used to **compare** some results with those of Python: this is an excellent way to check that you have understood the model, since two independent programs must give the same numbers.

The outputs in this book were produced with the following versions:

```text
Python      : 3.13.3
numpy       : 2.5.3
pandas      : 3.0.6
scipy       : 1.18.1
statsmodels : 0.15.0
scikit-learn: 1.9.1
```

> ⚠️ **Different versions sometimes give very slight differences** in the last decimal of the estimates (optimization algorithms, rounding), never in the conclusions. If your figures differ in the first one or two significant digits, that is a warning sign; if they differ in the last decimal, that is normal.

> 🧭 **Ready?** In chapter 1, we start with the simplest and most important model in all of statistics: the least squares line, which you met several times in Volume I, at last extended to several variables.
