# Chapter 2: Generalized Linear Models

> "Linear regression answers the question: *by how much does the mean change?*
> Generalized linear models answer the same question **for data that are not continuous, symmetric measurements**."

In chapter 1, we learned to explain a **continuous** variable (the amount of an order, a length of time) with other variables, using a line, a plane, a hyperplane. But look at the questions the owner really asks:

- "*Will this customer buy again within twelve months?*": the answer is **yes or no** (0 or 1);
- "*How many orders will they place this year?*": the answer is a **whole number** (0, 1, 2, 3…);
- "*How much will they spend?*": the answer is a **positive amount**, very skewed, sometimes zero.

There is nothing "normal" about these three variables: they take only two values, or only whole numbers, or only positive values. A least squares line suits them very badly: it predicts probabilities that are negative or above 1, it ignores the fact that the spread grows with the mean, it assumes symmetric errors that do not exist.

**Generalized linear models** (GLMs) fix this with a very simple idea, due to Nelder and Wedderburn (1972): keep what worked in linear regression (a **linear predictor** $x^\top\beta$, which combines the explanatory variables in a weighted sum) and change two things: the **distribution** of the response variable, and the **link** between the mean and the linear predictor. Linear regression becomes just one special case; **logistic regression** (yes/no), **Poisson regression** (counts) and **Gamma regression** (positive amounts) are three others, with **a single theory** and **a single estimation algorithm**.

## The path through this chapter

- **2.1 The GLM framework**: why the line is no longer enough; the three ingredients (distribution, linear predictor, link); the exponential family; the iteratively reweighted least squares algorithm (IRLS), followed step by step.
- **2.2 Logistic regression**: explaining a yes/no; odds and odds ratios; marginal effects; ROC, AUC, calibration.
- **2.3 Poisson and Gamma regression**: explaining a count (with exposure, overdispersion, the negative binomial distribution) and a positive amount.
- **2.4 Deviance, goodness of fit, model checking**: comparing nested models, reading residuals, spotting a model that does not hold up.
- ➕ **Going further**: generalized additive models, GAMs (2.5); zero-inflated and overdispersed models, and the Tweedie distribution (2.6).
- **Chapter summary**, with "the truth revealed": what our models recovered of the simulated mechanism.

> 📒 **The workbook.** The detailed calculations (IRLS programmed by hand, checks, model evaluations), nine guided applications and fourteen solved exercises are in the **workbook of exercises and applications**, chapter 2. The book points to it with a `📒 Practice` line at the end of each section.

> 💡 **The common thread: 2,000 customers of the shop.** We work on the file `data/customers.csv`: one customer per row, with their age, city, acquisition channel, annual spend, whether they bought again, and how many orders they placed. One column is special: `welcome_offer` (0 or 1) was **assigned at random** (the owner flipped a coin to decide who would receive a welcome voucher). We will come back to it: random assignment lets us answer "*does the offer make people buy again?*" without second thoughts.

> 📦 **The data are simulated.** As in Volume I, the dataset is made by a program (fixed seed), so that everyone can reproduce the same numbers. It has an enormous teaching advantage: **we know the truth**. At the end of the chapter we will reveal it, to see what our models recovered and what they missed. An additional file (`data/ch02-sessions.csv`, section 2.5) is also simulated; the dataset `data/satisfaction_survey.csv` (ratings from 1 to 5 by 1,200 respondents) is used in section 2.2.

> 🧭 **Tools.** The results come from `statsmodels` (R-style formulas: `"y ~ x1 + x2"`) and, for GAMs and the Tweedie distribution, from the R package `mgcv`, which also serves as a cross-check. The book shows only the essential calls: the rest of the code (checks, figures) is in the workbook and in the source files. For the theory of the earlier chapters, we refer you to Volume I (likelihood: section 3.2; tests: section 3.4) and to chapter 1 of this volume (linear regression, least squares).
