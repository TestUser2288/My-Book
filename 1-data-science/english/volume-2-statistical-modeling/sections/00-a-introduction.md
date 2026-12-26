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
