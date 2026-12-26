# Chapter 5: Survival Analysis

> "The question is not only *whether* the event will happen, but *when*, and what we can say about the people we have not yet seen leave."

The owner has a worry that every shopkeeper knows: **how long does a customer stay loyal?** She knows that 49% of her 2,000 customers had stopped buying by the end of 2025. But what about the others? Some arrived in 2019 and are still there; others signed up six months ago and simply have not had time to leave. Can we say that they "will never leave"? Of course not: we do not know yet. This is a very particular problem: **part of the information is incomplete, and yet it is not worthless**, since knowing that a customer stayed at least 40 months is precious information.

**Survival analysis** (also called *duration analysis*) is the branch of statistics that deals with this problem. Its name comes from medicine (how long a patient survives), but its applications go far beyond the hospital: the lifetime of a customer, a subscription or a machine, the time before a loan is repaid early, the length of a spell of unemployment, the time before the first claim on an insurance policy…

> 🧭 **What this chapter assumes.** Chapters 1 to 3 of Volume I (above all: probability distributions and the exponential distribution, maximum likelihood estimation, confidence intervals, tests, bootstrap) and chapter 2 of this volume (generalized linear models) for the idea of a "regression model with a link function". No prior knowledge of survival analysis is needed.

## The path through this chapter

- **5.1 Censoring and survival functions**: why the mean does not work, what censoring is, and the three functions (survival, hazard, cumulative hazard) that describe a duration.
- **5.2 The Kaplan-Meier estimator**: estimate the survival curve **without assuming a shape**, with its confidence interval, and compare groups (log-rank test).
- **5.3 The Cox proportional hazards model**: a regression for durations, the most widely used model in the field. How to fit it, interpret it and check it.
- **5.4 Parametric duration models**: exponential, Weibull, log-normal; extrapolate beyond the data and compute the **customer lifetime value**.
- ➕ **5.5 Going further: competing risks**: when several events can end the duration and rule each other out.
- **Chapter summary.** The guided applications and the solved exercises are in the **workbook** (chapter 5); the 📒 boxes in each section point to them.

## The data for this chapter

We use the file `data/customers.csv`, already introduced at the beginning of the volume: 2,000 customers of the shop who signed up between January 2019 and June 2025, observed until **December 31, 2025**. Five columns matter here:

| Column | Meaning |
|---|---|
| `tenure_months` | length of time during which the customer was **observed** (in months) |
| `churn` | **1** if the departure was observed, **0** if the customer was still there at the end of the observation (*censored* duration) |
| `welcome_offer` | 1 if the customer received a welcome offer, 0 otherwise, **assigned at random** |
| `acquisition_channel`, `age` | channel through which the customer arrived, age at signup |

> 📦 **Simulated data.** As in the whole volume, these data are **simulated** with a fixed seed, so we know the distribution that generated them. We will reveal it only at the end of the chapter (section 5.4.7), so that we can check what the methods recover, and what they recover poorly. Pretend that the owner does not know it.

> 🧭 **The tools.** The important estimators (Kaplan-Meier, log-rank, Cox likelihood, parametric maximum likelihood, cumulative incidences) were **written by hand**, to make sure we understand what they compute, then compared with the libraries: `statsmodels` (`SurvfuncRight`, `survdiff`, `PHReg`), `lifelines` and the R package `survival`, the reference in the field. These comparisons were run and their results are quoted in the text; the full code is in the **workbook** (applications 5.1 to 5.6) and in the file `build/tools_ch05.py`.
