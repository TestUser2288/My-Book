# Chapter 1: Linear Regression

> "All models are wrong, but some are useful."
> — George Box

In volume I, you learned to **describe** data (chapter 3: means, correlations) and to **compare** groups (Student and Welch tests). But the owner rarely asks questions that simple. She is more likely to ask:

- "**How much** does a 50-year-old customer who came through Social spend, *compared with* a 30-year-old customer who came through the shop?"
- "When I say that Social customers spend less, is it really the **channel**, or is it because they are younger?"
- "If all I know about a new customer is their age and channel, **what order value** can I predict? With what margin of error?"

To answer, we need a tool that links **one quantity to be explained** to **several explanatory variables at the same time**, that measures the effect of each one *all else being equal*, and that says honestly how much confidence the figures deserve. That tool is **linear regression**, the workhorse of applied statistics: it is used every day, it lies at the heart of more sophisticated models (the next chapters and volume III), and understanding it thoroughly makes everything else easier.

## The path through this chapter

- **1.1 The linear model and least squares**: write the model, compute the coefficients (by hand, then in code), understand why the solution is the right one (projection, Gauss-Markov theorem), and interpret the coefficients, including with categorical variables and logarithmic transformations.
- **1.2 Inference on the coefficients**: standard errors, $t$ and $F$ tests, confidence intervals and prediction intervals: what can we conclude, and with how much uncertainty?
- **1.3 Diagnostics**: check that the model is not seriously wrong: residuals, leverage, influential observations, multicollinearity.
- **1.4 Variable selection and model comparison**: which variables should we keep? Overfitting, the AIC and BIC criteria, cross-validation, and the traps of automatic selection.
- ➕ **Going further**: **regularization** (Ridge, Lasso, Elastic Net, 1.5), **robust regression** (1.6), and **mixed-effects models** for grouped data (1.7).
- **Chapter summary**, then, in the **workbook**, the guided applications and solved exercises of chapter 1.

> 💡 **The common thread: what the shop's customers spend per order.** We work on **2,000 customers** of the shop, observed over one year (age, acquisition channel, city, spending, and so on) and, for some of them, on their answers to a short satisfaction survey. These data are **simulated** (fixed seed): we therefore know the truth, and at the end of the study we can **check** that the method recovers it. This is a luxury that real life never offers, and it makes it very instructive to look at what regression does well… or less well.

> 📦 **The data files.** This chapter reads `data/customers.csv` (one customer per row); in 1.3, `data/monthly_sales.csv` (120 months of sales); and, from 1.4 on, `data/satisfaction_survey.csv` (answers to eight satisfaction questions). In 1.7, a small extra dataset (`data/ch01-pickup-points.csv`, 30 pickup points) is simulated with a fixed seed: the file is supplied.

> 💡 **Tools, and the place of code.** We use `statsmodels` (the reference module for statistical models in Python: results tables, tests, diagnostics), `numpy` (to redo the calculations by hand), `scikit-learn` (for regularization) and `matplotlib`. A few calculations in R (`lm`, `lme4`) were used to check that we get exactly the same numbers in the other great language of statistics (section 4.2 of volume I). In this book, code appears only when it shows **how to use a tool**: the numerical checks, the simulations and the figures are produced by hidden code (but code that is run, and therefore reproducible: it is in the source files of the repository), and their results are quoted in the text. The full applications, step by step, are in the volume's **workbook**.

> 🧭 **Notation.** We write vectors in bold lowercase ($\mathbf y$, $\boldsymbol\beta$), matrices in bold uppercase ($\mathbf X$), $n$ for the number of observations and $p$ for the number of **columns** of $\mathbf X$ (constant included). If linear algebra feels like a distant memory, reread sections 1.1.2 (matrices) and 1.1.3 (eigenvalues) of volume I; for minimizing a function, see section 1.3 of the same volume.
