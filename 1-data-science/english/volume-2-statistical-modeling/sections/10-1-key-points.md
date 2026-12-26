# Key points

> "An equation becomes a skill only on the day you can say, without notes, what it is for and when it lies."

This last chapter sets down **the essentials** of each chapter of the volume, so that you can come back to them.

| Chapter | What you should take away |
|---|---|
| **1. Linear regression** | $\hat{\boldsymbol\beta}=(\mathbf X^\top\mathbf X)^{-1}\mathbf X^\top\mathbf y$ is an **orthogonal projection**; Gauss-Markov says why it is the best linear unbiased estimator. A coefficient is read "all else being equal". We **check** (residuals, leverage, Cook, VIF) before we **believe** the tests. To choose a model: AIC, BIC, cross-validation, never $R^2$ alone. Regularize (Ridge, Lasso), resist outliers (Huber), account for groups (mixed effects). |
| **2. GLM** | A **distribution** from the exponential family, a **linear predictor**, a **link**: three choices, one framework. Estimation by **maximum likelihood** (IRLS). Logistic for 0/1 (odds ratio ≠ relative risk), Poisson and negative binomial for counts, Gamma for amounts, Tweedie for amounts with zeros. We check: deviance, residuals, calibration. |
| **3. Multivariate analysis** | **PCA** diagonalizes the covariance matrix: it *summarizes*. **Factor analysis** *models* hidden factors. **K-means** and hierarchical clustering group without labels, but **always return a result, even on noise**: we check the axes with parallel analysis, the clusters with the silhouette and their stability. |
| **4. Time series** | The order of the observations matters. **Stationarity** and **autocorrelation** are the basic language; ARIMA and SARIMA model the memory of the past and the seasonality. We evaluate by **forecasting unseen data** (backtest), against a naive benchmark. |
| **5. Survival** | **Censoring** makes naive means biased. $S(t)=e^{-H(t)}$ links survival, hazard and cumulative hazard. **Kaplan-Meier** estimates survival without assuming a distribution; **Cox** measures the effect of variables on the hazard (assumption: proportional hazards); parametric models extrapolate. |
| **6. Bayesian statistics and simulation** | **Posterior ∝ likelihood × prior.** Monte Carlo replaces the integral with a mean (error of order $1/\sqrt n$); **MCMC** simulates the distributions we cannot compute. A sampler is **diagnosed** ($\hat R$, ESS, traces); a model is **checked** (posterior predictive). |
| **➕ 7. Causal** | A causal effect is a difference between two worlds, only one of which is observed. **Randomization** removes selection bias. With observational data: DAGs, propensity score, difference-in-differences, instrumental variables. Each one replaces the missing information with an **assumption**. |
| **➕ 8. Design of experiments** | A good design (randomization, replication, blocks, factors varied **together**) makes the analysis simpler. ANOVA, $2^k$ factorial designs, fractional designs (aliases, resolution), response surfaces. |
| **➕ 9. Spatial** | Neighboring observations are not independent. **Moran**, **variogram**, **kriging**, **$K$ function**: a neighborhood, a dependence function, a comparison with a well-defined kind of randomness. |
| **Project** | Check → look → model → validate out of sample → quantify the uncertainty → decide → acknowledge the limits. |

> 💡 **Five ideas that run through the whole volume** (taken up from the introduction).
>
> 1. A model = a **signal** and a **noise**, explicitly separated.
> 2. **Maximum likelihood**: choose the parameters that make the data most plausible. Regression, GLM, ARIMA and survival are cases of it; the Bayesian approach is its extension.
> 3. **A model is evaluated on what it has not seen.**
> 4. **Assumptions are checked.**
> 5. **Association is not causation.**

> 📒 **Practice.** Workbook, chapter 10: the volume project (the shop's 2026 plan: forecast, logistic regression, Tweedie model, Cox model, customer value) and the forty-two self-assessment questions, with their answers and a grid that tells you which sections to reread.

## And now?

You now know how to **build, check and interpret** statistical models. **Volume III: Machine Learning** takes up the same cycle (data → model → out-of-sample evaluation → decision) with more flexible models (trees, forests, boosting, networks), whose first goal is **prediction**. Nothing you have learned here becomes useless: cross-validation, regularization, model checking and the difference between predicting and explaining are its foundation.

> ✅ **Key takeaway, quite simply.** A model is a map: it simplifies in order to serve. Your job, from now on, is to know **what the map shows**, **what it hides**, and **how to check** that you have not forgotten the river.
