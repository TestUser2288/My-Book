# Volume II: Statistical Modeling

*From linear regression to Bayesian methods.* English edition, the main version of the series: a book (PAGES pages) and an exercises and applications workbook (PAGES pages). The French version is in `../../french/volume-2-modelisation-statistique`.

- `sections/`: source of the book. `workbook/`: source of the exercises and applications.
- `book/`: generated files (assembled Markdown and PDFs). Do not edit by hand.
- `build/`: scripts. `figures/`: charts. Terms and names follow `../GLOSSARY.md`.
- `data/`: datasets, generated with fixed seeds by `build/shop_data2.py`, `build/data_ch0N.py` and `build/sim_ch07.py` (`ch05-competing-risks.csv` is written by section 5.5).

Commands: `make check` reruns all the code without writing anything and reports differences (0 errors expected, about 25 minutes), `make pdf` assembles `book/` and builds both PDFs, `make help` lists the rest.

**Contents**

| Chapter | Topics |
|---|---|
| Introduction | from description to modeling; map of the volume; data and environment |
| 1. Linear regression | least squares, inference, diagnostics, selection; ➕ Ridge/Lasso, robust regression, mixed effects |
| 2. Generalized linear models | exponential family, logistic, Poisson, Gamma, deviance; ➕ GAM, Tweedie |
| 3. Multivariate analysis | PCA, factor analysis, clustering; ➕ CA/MCA, discriminant analysis |
| 4. Time series | stationarity, ARIMA/SARIMA, forecasting; ➕ VAR/GARCH, Kalman, Prophet |
| 5. Survival analysis | censoring, Kaplan-Meier, Cox, parametric models; ➕ competing risks |
| 6. Bayesian statistics and simulation | priors, Monte Carlo, MCMC, model checking; ➕ extreme values, copulas |
| ➕ 7. Causal inference | potential outcomes, DAGs, propensity scores, difference-in-differences, instruments |
| ➕ 8. Design of experiments | ANOVA, factorial and fractional designs, response surfaces |
| ➕ 9. Spatial statistics | Moran, variogram, kriging, point processes |
| Closing pages (book) | key points |
| Workbook | exercises and applications for every chapter; the project "the shop's 2026 plan"; 42 self-assessment questions |
