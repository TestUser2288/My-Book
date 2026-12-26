## Chapter 1 summary

You now know how to:

- **write and solve** a linear model $\mathbf y=\mathbf X\boldsymbol\beta+\boldsymbol\varepsilon$ with the normal equations, understand why the solution is an **orthogonal projection**, and prove the **Gauss-Markov** theorem;
- **interpret** the coefficients (categorical variables through dummies, "all else being equal", models in logarithms, back-transformation to predict a mean);
- **do inference**: standard errors, $t$ tests and $F$ tests of nested models, confidence and **prediction** intervals, pairs bootstrap, knowing under which assumptions they are valid;
- **make a diagnosis**: residual plots, Breusch-Pagan and Durbin-Watson tests, **leverage** and **Cook's distance**, **VIF**, robust standard errors, and remedy the defects (transform, center, change the model);
- **choose a model** without cheating: AIC, BIC, cross-validation (PRESS), nested tests, and be wary of automatic selection;
- (optionally) **regularize** (Ridge, Lasso, Elastic Net) when there are many variables, **resist** outliers (Huber, quantile regression) and **model grouped data** (mixed effects, shrinkage).

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.12 and exercises 1.1 to 1.13 (with solutions) cover, in the order of the chapter, everything there is to practice.

Chapter 2 generalizes regression to responses that are **neither continuous nor normal**: does a customer repurchase (yes/no)? How many orders do they place (a whole number)? This is the setting of **generalized linear models**, of which the linear regression of this chapter is the simplest special case.
