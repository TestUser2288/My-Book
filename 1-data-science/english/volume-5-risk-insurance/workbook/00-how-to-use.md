# How to use this workbook

> "You understand by reading, you remember by calculating."

This workbook is the **companion to the book** of Volume V (*Risk and Insurance*). The book explains the ideas; the workbook puts them to work. It contains, chapter by chapter, **guided applications**, **exercises** and their **solutions**, then the **volume project** (building a pricing model with validation and regulatory notes) and the self-assessment.

## How to work with this workbook

1. **Read the section of the book first.** Each section that is continued here ends with a line like this one:
   > 📒 **Practice.** Workbook, chapter 1: application 1.1, exercises 1.1 to 1.4.
2. **Try before you look at the solution.** The statements are gathered under *Exercises*, the solutions under *Solutions* in the same chapter: this way you can search without seeing the answer.
3. **Calculate by hand first.** In this volume, almost every formula can be checked on three or four contracts: do it with a pencil before you write any code. The code confirms; it does not replace understanding.
4. **Do the applications in order**: each one tells the story of a small study, with a question, steps, code and a reading of the results.
5. **Compare with the programmed truth.** The data of this volume are simulated: when the workbook suggests it, reread the estimate in the light of the mechanism that produced the data. In practice, you will never have this chance: that is exactly what makes validation indispensable.
6. **State the uncertainty.** A risk figure without an interval, without assumptions and without a period is not a result.

## Numbering and levels

Each chapter of the workbook goes with the chapter of the book that has the same number.

| Item | Numbering | Example |
|---|---|---|
| Application | `Application N.k` | Application 2.1: first application of chapter 2 |
| Exercise | `Exercise N.k` | Exercise 2.3: third exercise of chapter 2 |
| Solution | `Solution N.k` | Solution 2.3: solution to exercise 2.3 |

The difficulty of the exercises is shown by stars:

| Level | Meaning |
|----------|----------------------------------------|
| ⭐ | direct application of a formula or an idea seen in the section |
| ⭐⭐ | asks you to combine two ideas, or for a short piece of reasoning |
| ⭐⭐⭐ | asks for some thought, a proof or a small experiment |

An exercise names the section of the book it puts into practice, for example "(section 1.2)".

## Data and environment

The data are those of the book, in the `data/` folder. All the datasets are **simulated** with fixed seeds (script `build/risk_data5.py`), except `credit_default.csv` (real dataset, UCI, CC0 license): your results will be identical to those of the book. The full catalog, with the columns of each file, is in the section "The volume's map, data, and environment" of the book; here are the essentials.

| Family | Files | Chapters |
|---|---|---|
| Credit | `credit_default`, `consumer_loans`, `recoveries`, `revolving_defaults`, `ifrs9_portfolio`, `ratings_panel`, `macro_default_rates` | 1, 3, 4 |
| Non-life and health insurance | `auto_policies`, `auto_claims`, `triangle_liability`, `triangle_property`, `triangle_shock`, `health_members` | 2, project |
| Markets and losses | `market_returns`, `yield_curve`, `operational_losses` | 3, 7 |
| Life insurance and reinsurance | `population_mortality`, `life_portfolio`, `large_claims`, `annual_cat` | 5, 6, 7 |
| Fraud and Takaful | `aml_transactions`, `aml_accounts`, `takaful_funds` | 4 |

> ⚠️ **The truth files are not inputs.** `triangle_*_truth`, `market_truth`, `mortality_truth`, `mortality_true_kt` and `aml_truth` contain the right answer that the model is supposed to find, or the reality still to come. They serve to **judge** a result afterwards, never to obtain it. Using them as input features would be data leakage (Volume III, section 1.1).

Each chapter of the workbook **stands alone**: it starts with its imports and reloads its data. The applications are sized to run in **a few tens of seconds** on an ordinary computer, with no graphics card and no network.

## Running the code

Work from the volume's folder (the one that contains `data/`), because the paths are relative (`data/consumer_loans.csv`). You can work in a Jupyter notebook, in an editor with the `python` command, or in an interactive terminal.

> ⚠️ **Paths.** If Python answers `FileNotFoundError`, it is almost always because you are not in the right folder: check with `import os; print(os.getcwd())`.

> ⚠️ **Seeds.** The simulations of the workbook set their seed (`np.random.default_rng(42)`, for example). If you change the seed, your figures will change a little: it is an excellent way to **see the uncertainty** of a tail estimate, but then do not compare your results with those of the solution to the last decimal.

## Checking your installation

Two short blocks check that the libraries are installed and that the data load. The version numbers may differ from ours (see the book), as long as everything runs.

**1. The libraries.**

```python
import sys
from importlib import import_module
from importlib.metadata import version
print("python", sys.version.split()[0])
for p in ["numpy", "pandas", "scipy", "sklearn", "statsmodels", "arch", "lifelines", "matplotlib"]:
    import_module(p)                              # fails if the library is missing
    print(f"{p:12s}", version("scikit-learn" if p == "sklearn" else p))
```
<!--output-->
```text
python 3.13.3
numpy        2.5.3
pandas       3.0.6
scipy        1.18.1
sklearn      1.9.1
statsmodels  0.15.0
arch         8.0.0
lifelines    0.30.3
matplotlib   3.11.2
```

**2. The data and a first model.** We load the loan portfolio, check the default rate, then fit the simplest frequency model in insurance (a single coefficient, with the exposure as an offset):

```python
import numpy as np
import pandas as pd
import statsmodels.api as sm

loans = pd.read_csv("data/consumer_loans.csv")
auto = pd.read_csv("data/auto_policies.csv")
print("loans:", len(loans), "| 12-month default rate:", round(loans["default_12m"].mean(), 4))

X = np.ones((len(auto), 1))
model = sm.GLM(auto["n_claims"], X, family=sm.families.Poisson(), offset=np.log(auto["exposure"])).fit()
print("estimated annual frequency:", round(float(np.exp(model.params.iloc[0])), 4))
```
<!--output-->
```text
loans: 40000 | 12-month default rate: 0.0597
estimated annual frequency: 0.0661
```

You should read a version for each library, **40,000 loans with a default rate of about 6%**, and an **annual frequency of about 6.6%** (the number of claims divided by the total exposure, which is what the GLM finds).

## A quick starting check

Eight questions to check that the tools of the earlier volumes are in place. Answer in writing, then compare with the solutions below; each solution names the volume to reread if you hesitated. There is no grade: the aim is to know **where to go back** before you start.

1. A loan has a probability of default of 2%. Out of 100 **independent** loans, what is the probability that at least one defaults?
2. Out of 10,000 independent loans with a probability of default of 2%, what are the expected value and the standard deviation of the number of defaults?
3. A contract has an annual claim frequency of 0.065 and was in force for half a year. In the Poisson model, what is the probability that it had no claim?
4. In a logistic regression, $\text{logit}(p) = -3 + 0.5\,x$. What is the probability of default for $x=2$, and by what factor are the **odds** multiplied when $x$ increases by one unit?
5. In a Poisson GLM with a log link, the coefficient of a zone is 0.20 relative to the reference zone. By what factor is the frequency multiplied?
6. Why is a **random** split between training and test misleading when the contracts are observed over three successive years?
7. A model announces "no default" for every loan of a portfolio in which 6% of the loans default. What is its accuracy? What is the AUC of a model that ranks at random?
8. Property damage claims have a standard deviation of about \$1,800. What is the standard deviation of the **mean** of 5,000 independent claims?

```python
from math import exp, sqrt

print("Q1:", round(1 - 0.98**100, 4))
print("Q2:", 10000 * 0.02, "and", round(sqrt(10000 * 0.02 * 0.98), 2))
print("Q3:", round(exp(-0.065 * 0.5), 4))
p = 1 / (1 + exp(-(-3 + 0.5 * 2)))
print("Q4:", round(p, 4), "and", round(exp(0.5), 3))
print("Q5:", round(exp(0.20), 3))
print("Q7:", 1 - 0.06)
print("Q8:", round(1800 / sqrt(5000), 1))
```
<!--output-->
```text
Q1: 0.8674
Q2: 200.0 and 14.0
Q3: 0.968
Q4: 0.1192 and 1.649
Q5: 1.221
Q7: 0.94
Q8: 25.5
```

**Solutions to the starting check.**

1. $1-0.98^{100}\approx 0.8674$: almost certain, despite a small individual probability (Volume I, section 2.1).
2. Binomial: expected value $10{,}000\times 0.02=200$, standard deviation $\sqrt{10{,}000\times0.02\times0.98}\approx 14.0$ (Volume I, section 2.2).
3. $e^{-0.065\times0.5}\approx 0.968$: the number of claims follows a Poisson distribution with mean $\lambda\times\text{exposure}$ (Volume II, section 2.3).
4. $\text{logit}(p)=-2$, so $p=1/(1+e^{2})\approx 0.119$; the odds are multiplied by $e^{0.5}\approx 1.649$ (Volume II, section 2.2).
5. $e^{0.20}\approx 1.221$: a coefficient in a GLM with a log link is the **logarithm of a multiplicative factor** (Volume II, section 2.3).
6. A random split puts contracts that come **after** those of the test into the training set: the model "sees the future", and its performance is overestimated. We validate **out of time** (learn on 2022-2023, test on 2024) (Volume III, section 1.1).
7. The accuracy is 94%, and yet the model detects nothing: accuracy is misleading when the event is rare. A random ranking has an **AUC of 0.5** (Volume III, section 5.1).
8. $1800/\sqrt{5000}\approx 25.5$ dollars: the standard deviation of the mean decreases as $1/\sqrt n$ (Volume I, section 2.4).

If more than two questions gave you trouble, first reread the sections of Volumes I and II named above: they are the foundation of this volume.

## Contents of the workbook

| Chapter | Contents |
|----------|----------------------------------------|
| 1. Credit risk and scoring | build and evaluate a scorecard, compare default models, measure Gini and KS; ➕ WOE and IV, IFRS 9 expected loss, transition matrices |
| 2. Actuarial modeling | frequency and severity, building a tariff, reserving with triangles; ➕ pricing GLMs and credibility, *chain ladder* and Mack, health insurance |
| 3. Risk measures and stress tests | VaR and ES by three methods, stress scenarios; ➕ operational risk, backtesting |
| 4. Regulatory frameworks | Basel capital, the Solvency SCR, sharing the surplus of a Takaful fund; ➕ fraud and anti-money laundering |
| ➕ 5. Life insurance | life table, premiums and reserves, Lee–Carter model |
| ➕ 6. Reinsurance | pricing an excess of loss treaty, comparing covers |
| ➕ 7. Asset-liability management and portfolios | duration and matching, efficient frontier |
| Project and self-assessment | a pricing model with out-of-time validation and regulatory notes, then questions to check what you have learned |
