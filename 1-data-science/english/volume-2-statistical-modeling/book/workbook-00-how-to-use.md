# How to use this workbook

> "You understand by reading, you remember by practicing."

This workbook is the **companion to the book** of Volume II (*Statistical Modeling*). The book explains the ideas; the workbook puts them to work. It contains, chapter by chapter, **guided applications** on data, **exercises** and their **solutions**, then the **volume project** and the self-assessment.

## How to work with this workbook

1. **Read the section of the book first.** Each section that is continued here ends with a line like this one:
   > 📒 **Practice.** Workbook, chapter 2: application 2.1, exercises 2.1 to 2.4.
2. **Try before you look at the solution.** The statements are gathered under *Exercises*, the solutions under *Solutions* in the same chapter: this way you can search without seeing the answer.
3. **Type the code yourself** rather than copying it: change it, break it, read the error messages. It is the only way to learn to program.
4. **Do the applications in order**: each one tells the story of a small study, with a question, steps, code and a reading of the results.

## Numbering and levels

Each chapter of the workbook goes with the chapter of the book that has the same number.

| Item | Numbering | Example |
|---|---|---|
| Application | `Application N.k` | Application 2.1: first application of chapter 2 |
| Exercise | `Exercise N.k` | Exercise 2.3: third exercise of chapter 2 |
| Solution | `Solution N.k` | Solution 2.3: solution to exercise 2.3 |

The difficulty of the exercises is shown by stars:

| Level | Meaning |
|---|---|
| ⭐ | direct application of a formula or an idea seen in the section |
| ⭐⭐ | asks you to combine two ideas, or for a short piece of reasoning |
| ⭐⭐⭐ | asks for some thought, a proof or a small simulation |

An exercise names the section of the book it puts into practice, for example "(section 1.2)".

## Data and environment

The data are those of the book, in the `data/` folder:

| File | Contents |
|---|---|
| `customers.csv` | 2,000 customers: age, city, acquisition channel, welcome offer (assigned at random), orders, spend, repurchase, tenure |
| `satisfaction_survey.csv` | eight satisfaction questions for 1,212 respondents |
| `monthly_sales.csv` | monthly revenue, 2016 to 2025 |

Some chapters add their own datasets (for example `ch07-*.csv`): they are supplied, and the script that produces them is in `build/`. All the data are **simulated**, with fixed seeds: your results will be identical to those of the book.

Each chapter of the workbook **stands alone**: it starts by reloading its data and redoing its imports, so you can do it without having run anything else. The installation you need is described at the beginning of the book, in the section "The working environment".

## Running the code

Work from the volume's folder (the one that contains `data/`), because the paths are relative (`data/customers.csv`). You can work in a Jupyter notebook, in an editor with the `python` command, or in an interactive terminal. The R blocks are run from the same folder.

> ⚠️ **Paths.** If Python answers `FileNotFoundError`, it is almost always because you are not in the right folder: check with `import os; print(os.getcwd())`.

## Checking your installation

Before you start, this short block checks that the data can be found and that the main libraries are installed.

```python
import pandas as pd, numpy as np, scipy, statsmodels, sklearn
customers = pd.read_csv("data/customers.csv")
print(customers.shape)
print("statsmodels", statsmodels.__version__)
```
<!--output-->
```text
(2000, 12)
statsmodels 0.15.0
```

You should read `(2000, 12)`, then a version of `statsmodels`. If the loading fails, reread the box above; if a library is missing, install it with `pip install statsmodels scikit-learn` (see the book).

## Contents of the workbook

| Chapter | Contents |
|---|---|
| 1. Linear regression | applications and exercises on least squares, inference, diagnostics, variable selection, regularization |
| 2. Generalized linear models | logistic regression, counts, positive amounts, deviance |
| 3. Multivariate analysis | PCA, factor analysis, clustering |
| 4. Time series | stationarity, ARIMA, forecasting |
| 5. Survival analysis | Kaplan-Meier, Cox, parametric models |
| 6. Bayesian statistics and simulation | priors, Monte Carlo, MCMC |
| 7 to 9 (optional) | causal inference, design of experiments, spatial statistics |
| Project and self-assessment | the shop's plan for the coming year, then 42 questions to check what you have learned |
