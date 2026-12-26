## Chapter 5 summary

You can now:

- **recognize censoring** and explain why the mean of all durations, the mean of the events alone and the proportion of events are all **biased**; tell apart right, left and interval censoring and **truncation** (late entry); state the assumption of **non-informative censoring**;
- handle the three functions of a duration, **survival** $S(t)$, **hazard** $h(t)$ and **cumulative hazard** $H(t)$, linked by $S=e^{-H}$, and the formula $E[T]=\int_0^\infty S(t)\,dt$;
- write the **likelihood with censoring** $\ell=\sum[\delta_i\ln h(y_i)-H(y_i)]$ and derive from it the constant rate $\hat\lambda=D/\sum y_i$;
- compute the **Kaplan-Meier estimator** by hand and in code, its confidence intervals (**Greenwood**, log-log), the **median** and the **restricted mean survival time**; compare groups with the **log-rank** test and its variants;
- fit and interpret a **Cox model**: partial likelihood, hazard ratios, **ties** (Breslow, Efron), **checking proportionality** (log-log plot, Grambsch-Therneau score test), **time-dependent covariates** and **immortal time bias**, predicted survival curves, **concordance index**;
- fit **parametric models** (Weibull, log-normal, log-logistic) by maximum likelihood, read an **acceleration factor**, move from AFT to proportional hazards ($\beta=-\gamma/\sigma$ for the Weibull), choose with the **AIC** and **Cox-Snell residuals**, **extrapolate** and compute a **customer lifetime value** with a sensitivity analysis;
- (optionally) handle **competing risks**: **Aalen-Johansen** cumulative incidences, why "1 − KM" is wrong, the **cause-specific model** versus **Fine and Gray**.

Two messages to keep in mind. **A survival figure only means something together with its treatment of censoring and its assumptions** (non-informative censoring, proportionality, shape of the distribution): we state them, we check them when possible, and otherwise we measure their influence. And **randomization remains the strongest weapon**: the welcome offer has a measurable causal effect because it was assigned at random; for the variables that were not randomized (the channel, the age), the results are **associations**.

> 📒 **Practice.** The workbook (chapter 5) gathers six guided applications and thirteen solved exercises.

Chapter 6 changes perspective: instead of looking for *one* estimate and its uncertainty, **Bayesian statistics** assigns a **probability distribution** to the parameters themselves, and **simulation** (Monte Carlo, MCMC) makes it possible to compute what algebra cannot.
