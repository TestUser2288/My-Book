# Introduction: why risk modeling is a discipline of its own

> "We do not measure a risk in order to know it, but to decide what we can afford to lose."

## Where the earlier volumes left us

The first four volumes gave you a complete toolbox: **probability** and **statistics** (Volume I), **regression models** and **duration models** (Volume II), a **rigorous approach to predictive modeling** (Volume III), then the means to **put a model into service and monitor it** (Volume IV). With all this, you know how to build a model that predicts well, you know how to prove that it predicts well on data it has never seen, and you know how to keep it running.

This volume changes the **question**. Until now, we asked: *what is the best prediction?* We now ask: **how much can we lose, with what probability, and what do we do with that number?** A bank that lends money does not only want to know which borrowers may fail to repay; it has to decide **at what rate to lend**, **how much to set aside** and **how much capital to keep** in order to survive a bad year. A mutual insurer does not only want to predict the number of claims; it has to set a **premium**, build up a **reserve** for claims that have not been paid yet (or not even reported yet), and prove to a supervisor that it will be able to keep its promises.

In this volume, the common thread is therefore no longer a shop but two fictional organizations, **a bank** (a lender) and **a mutual insurer**, with no name and no country. Amounts are in \$. The data are, as always, **simulated** with fixed seeds, with one exception (a real dataset of credit card defaults, which you already met in Volume III): you will get exactly the same figures as in the book.

## A risk is a possible loss, with numbers attached

### Three ingredients

In everyday life, "risk" loosely means whatever could go wrong. In modeling, the word has a precise meaning: a risk is a **possible loss whose probability and size we can put a number on**. So there are always three ingredients: an **event** (a borrower does not repay, a driver reports an accident, a market collapses), the **probability** that this event happens over a given horizon, and the **financial consequence** if it does.

Credit is the simplest case to write down. For a loan, we write PD for the one-year **probability of default**, EAD for the **exposure at default** (what the bank has lent and has not yet got back when the borrower stops paying) and LGD for the **loss given default** (the share of that exposure that the bank never gets back, after security and recovery). The **expected loss** of the loan is the product of the three:

$$\text{EL} = \text{PD} \times \text{LGD} \times \text{EAD}.$$

Here are three loans, to be worked out by hand:

| Loan | EAD (\$) | PD | LGD | Expected loss (\$) |
|---|---|---|---|---|
| A | 10,000 | 1% | 45% | 10,000 × 0.01 × 0.45 = 45 |
| B | 20,000 | 4% | 40% | 20,000 × 0.04 × 0.40 = 320 |
| C | 5,000 | 10% | 60% | 5,000 × 0.10 × 0.60 = 300 |
| **Total** | 35,000 | | | **665** |

Loan B is four times as risky as A in terms of probability, but its expected loss is more than seven times as large: the exposure counts as much as the probability. And loan C, the smallest, costs almost as much as B because its probability of default and its loss given default are both high. These three abbreviations, PD, LGD and EAD, structure chapter 1 and come back in chapter 4 in the capital rules.

### The expected loss, and everything it leaves out

The expected loss is an **average**. It is useful: it is what we charge in the interest rate or in the premium, on the understanding that, over many contracts, the average losses will be covered by the income. But an average says nothing about what happens in **a bad year**, and yet it is that bad year that causes bankruptcy.

Take a portfolio of 10,000 identical loans: an EAD of \$10,000, a PD of 2%, an LGD of 45%. The expected loss is 10,000 × 10,000 × 0.02 × 0.45, that is, \$900,000. Let us imagine two worlds.

- **Independent defaults.** Each borrower defaults or not, regardless of the others. The number of defaults then follows a binomial distribution: 200 on average, with a standard deviation of about 14. It is very unlikely that we would see many more: even in the worst one-thousandth of cases, we barely exceed 245 defaults.
- **Correlated defaults.** The borrowers share a **common factor** (the state of the economy): when the economy does badly, many of them default together. Each one keeps its average probability of 2%, but the defaults are no longer independent.

```python hide
import numpy as np
from scipy.stats import norm, binom
import sys
sys.path.insert(0, "build")
import style
style.setup()
import matplotlib.pyplot as plt

N, EAD, PD, LGD, RHO = 10000, 10000, 0.02, 0.45, 0.15
EL = N * EAD * PD * LGD
rng = np.random.default_rng(7)
S = 100000
d_ind = rng.binomial(N, PD, S)
z = rng.standard_normal(S)
p_cond = norm.cdf((norm.ppf(PD) - np.sqrt(RHO) * z) / np.sqrt(1 - RHO))
d_cor = rng.binomial(N, p_cond)
res = {}
for name, d in (("independent", d_ind), ("correlated", d_cor)):
    loss = d * EAD * LGD
    q = np.quantile(loss, 0.999)
    res[name] = dict(mean=loss.mean(), sd=loss.std(), q=q, es=loss[loss >= q].mean())
    print(f"{name:13s} mean ${loss.mean()/1e6:6.3f}M | standard deviation {loss.std()/1e6:6.3f} | 99.9% quantile {q/1e6:6.3f} | 99.9% ES {res[name]['es']/1e6:6.3f} | ratio to the expected loss {q/EL:5.2f}")
print("expected loss ($ million):", EL / 1e6)
print("99.9% quantile of the number of defaults (binomial distribution):", int(binom.ppf(0.999, N, PD)))
print("largest number of defaults (independent):", int(d_ind.max()), "| (correlated):", int(d_cor.max()))
print("share of defaults in the large-portfolio limit, 99.9% quantile:", round(norm.cdf((norm.ppf(PD) + np.sqrt(RHO) * norm.ppf(0.999)) / np.sqrt(1 - RHO)), 4))

fig, axes = plt.subplots(1, 2, figsize=(10, 3.4), sharey=False)
for ax, (name, d), col in zip(axes, (("Independent defaults", d_ind), ("Correlated defaults", d_cor)), (style.BLUE, style.ORANGE)):
    loss = d * EAD * LGD / 1e6
    ax.hist(loss, bins=np.linspace(0, 12, 121), color=col, alpha=0.9)
    q = np.quantile(loss, 0.999)
    ax.axvline(EL / 1e6, color=style.INK, lw=1.2)
    ax.axvline(q, color=style.RED, lw=1.2, ls="--")
    ax.set_title(name)
    ax.set_xlabel("annual loss of the portfolio ($ million)")
    ax.set_xlim(0, 12)
    x_el = q if q < 2 else EL / 1e6                       # keeps the label off the dashed line when the two lines are close
    ax.text(x_el + 0.2, ax.get_ylim()[1] * 0.92, "expected loss", fontsize=8, color=style.INK, ha="left")
    ax.text(q + 0.2, ax.get_ylim()[1] * 0.70, "99.9% quantile", fontsize=8, color=style.RED, ha="left")
axes[0].set_ylabel("number of scenarios")
style.save(fig, "ch00-tail-loss.png")
```
<!--output-->
```text
independent   mean $ 0.900M | standard deviation  0.063 | 99.9% quantile  1.098 | 99.9% ES  1.114 | ratio to the expected loss  1.22
correlated    mean $ 0.899M | standard deviation  0.979 | 99.9% quantile  7.848 | 99.9% ES  9.304 | ratio to the expected loss  8.72
expected loss ($ million): 0.9
99.9% quantile of the number of defaults (binomial distribution): 245
largest number of defaults (independent): 260 | (correlated): 3022
share of defaults in the large-portfolio limit, 99.9% quantile: 0.1763
figure: ch00-tail-loss.png
```

![Distribution of the annual loss of the same portfolio of 10,000 loans (expected loss: \$0.9M), in two worlds. Left, independent defaults: everything is concentrated around the mean. Right, defaults correlated through a common factor: the mean is the same, but the distribution has a long tail.](figures/ch00-tail-loss.png)

The two portfolios have **the same expected loss**, \$900,000. Yet in the independent world, the loss in the worst one-thousandth of years is about \$1.1M, that is, 22% more than the average; in the correlated world, it is about \$7.8M, nearly **nine times** the expected loss. A bank that had kept "a little more than the expected loss" in reserve would go bankrupt in the second world.

> 💡 **The central idea of the volume.** What threatens a financial institution is not the **average** loss but the **tail**: the rare years in which everything goes wrong at the same time. We therefore separate the **expected** loss (which we forecast and charge for) from the **unexpected** loss (the gap between a bad year and the average), for which we **tie up capital**. Measuring this tail (VaR, expected shortfall, regulatory capital) is the subject of chapters 3 and 4.

This experiment also teaches a modeling lesson: **the correlation does not show up in the data of any single loan**. A model that predicts perfectly the probability of default of each borrower taken alone would still give, here, a completely false picture of the risk of the portfolio. We will meet this common factor again in the Basel formula (section 4.1).

## Three trades, one logic

This volume covers three broad fields. Their vocabularies differ, but their structure is the same: a **random loss**, modeled in two steps (how many times, then how much each time; or a probability, then an amount), and a **decision** that the number informs.

| Field | What is random | Decision that the number informs | Chapters |
|---|---|---|---|
| **Credit** (the bank) | a borrower's default, the loss it leaves behind | grant or decline a loan, set its rate, provision, tie up capital | 1, 3, 4 |
| **Insurance** (the mutual insurer) | the number and cost of claims, the date they are settled, how long people live | set a premium, build up reserves, choose reinsurance, check solvency | 2, 4, 5, 6 |
| **Markets and capital** | the value of a portfolio of assets, the yield curve, operational losses | measure a risk, simulate a shock, match assets to liabilities | 3, 7 |

The same mechanism appears everywhere: a **frequency model** (how many) and a **severity model** (how much each time) combine into an **aggregate loss**, whose tail we study. For a loan portfolio, the "frequency" is the number of defaults and the "severity" is EAD × LGD; for car insurance, they are the number of claims and their cost; for operational risk, the number of incidents and their amount. Learn this pattern once, and you will recognize it throughout the volume.

## The loop: measure, decide, validate

Risk modeling follows a loop in three steps, which each chapter goes through in its own way.

1. **Measure.** Estimate a probability, a distribution or a cost from data. The tools are those of the earlier volumes (logistic regression, GLMs, time series, machine learning methods), but the number produced is not a "prediction" to be judged case by case: it is an **estimate** of a quantity (a probability, an expected value, a quantile) whose uncertainty we must know.
2. **Decide.** Turn this number into an action: a **price** (the premium, the interest rate), a **reserve** (the money set aside for a debt whose amount we do not know yet), a **capital** requirement (the own funds that act as a cushion). These are three decisions of different kinds, and we will see that the same model cannot always serve all three.
3. **Validate.** Check that the number **holds up**: on out-of-time data, by comparison with what actually happens (backtesting), through deliberate shocks (stress tests), through an independent look (model validation). And, because of regulation, validation is not optional.

The volume is organized around this loop. Chapter 1 (credit) and chapter 2 (non-life insurance) show how to **measure** and **price**; chapter 3 shows how to **measure** a tail and **put it under stress**; chapter 4 explains the **regulatory framework** that governs the three steps; chapters 5 to 7 extend the work to life insurance, reinsurance and asset-liability management.

## What makes the discipline different

The methods are the ones you know. Yet four features make risk modeling a trade of its own.

### Rare events and heavy tails

Defaults, large claims and crashes are **rare**, and they are the ones that count. A model that is excellent on the great mass of cases can be poor where mistakes are expensive. Average accuracy is no longer enough: a model that announces "no default" is wrong for 6% of the loans in our data, and yet it is 94% accurate. Heavy-tailed distributions (Pareto, lognormal, extreme value distributions) often replace the normal distribution, and the extreme quantiles (the worst one-thousandth) have to be read from data that contain almost no such cases.

### Results that arrive late

A loan granted today reveals its default in one year, sometimes three; a liability claim that occurred this year may be settled in twelve years; a life insurance contract takes decades to run its course. There is no "test set" that we can consult right away. So we work with incomplete claims **triangles**, defaults observed over a fixed window, mortality projections. Reality answers late, and we have to decide before it does.

### Numbers that commit us, and that are regulated

A premium is a contract; a reserve appears in the accounts; a capital requirement is imposed by the regulator. A wrong number therefore has immediate consequences (a badly set price attracts the bad risks and drives away the good ones), and the regulatory framework imposes methods, documentation and validation. A model is not only an analysis tool: it is an **audited** object.

### Model risk

Every model is a simplification, and what it simplifies away may be exactly what matters. **Model risk** is the possible loss due to a model that is wrong, badly used or badly understood. It takes many forms, which this volume illustrates: a correlation that was ignored (the experiment above), an assumption of the triangle method that no longer holds when inflation changes, a default model that is excellent in calm times and mediocre in a crisis, a tail estimated on too few points.

> ⚠️ **A model that is well calibrated on average can be wrong where it matters.** The mean predicted probability of default can be right (6% predicted for 6% observed) while the model is off by a factor of two for the worst borrowers, or while its tail systematically underestimates crisis years. The volume therefore insists on checks **by bands**, **out of time** and **in the tails**.

This book has one happy peculiarity: since our data are **simulated**, we know the truth (the true probability of default, the true future amount of the claims, the true mortality). We can therefore do what is impossible in real life: **compare each estimate with the programmed truth**. It is a luxury of teaching: in practice, we will never know for certain whether a reserve was right, only whether it turned out to be sufficient.

## What the earlier volumes give you

This volume assumes that you have the following tools; we point to them rather than building them again.

| What you need in this volume | Where to find it |
|---|---|
| Probability, expected value, variance, common distributions, law of large numbers | Volume I, sections 2.2 to 2.4 |
| Estimation, confidence intervals, tests | Volume I, sections 3.2 to 3.5 |
| Logistic regression (the heart of scoring) | Volume II, section 2.2 |
| Poisson and Gamma regressions (frequency, severity) | Volume II, section 2.3 |
| Deviance, goodness of fit, excess zeros, Tweedie distribution | Volume II, sections 2.4 and 2.6 |
| Time series, GARCH | Volume II, chapter 4, section 4.4 |
| Survival, censoring | Volume II, chapter 5 |
| Monte Carlo methods, extreme value theory, copulas | Volume II, sections 6.2, 6.5 and 6.6 |
| Validation, data leakage, baselines | Volume III, sections 1.1 to 1.4 |
| Classification metrics, calibration, interpretability | Volume III, sections 5.1 to 5.3 |
| Monitoring a model in service, drift, population stability index (PSI) | Volume IV, chapter 4 (4.3 and 4.7) |

## Six ideas that come back throughout the volume

> 💡 **The six ideas.**
> 1. **A risk is measured in three steps**: a frequency or a probability, a severity, a dependence. Forgetting the dependence means underestimating the tail.
> 2. **The average is charged for, the tail is covered by capital.** Expected loss and unexpected loss are two quantities, with two tools.
> 3. **A risk figure is a convention.** A one-day 99% VaR, a one-year capital requirement, a "best estimate" reserve: each number can be read only together with its assumptions.
> 4. **Reality answers late**: we validate out of time, we compare with what actually happened, we plan the backtest.
> 5. **Price, reserve and capital are three decisions**: three possible models, three horizons, three levels of precision required.
> 6. **The model itself is a risk.** We document its assumptions, we test it in the tails, we have someone else review it.

## How to work with this volume

### A book, and its workbook

Like the earlier ones, this volume is published as **two books**. The **book** you are reading explains: intuitions, examples worked by hand, proofs, pitfalls. It contains neither exercises nor solutions. The **Exercises and Applications Workbook** contains the guided applications, the solved exercises, the **volume project** (building a pricing model, with validation and regulatory notes) and the self-assessment. A line like this one closes each section:

> 📒 **Practice.** Workbook, chapter 1: application 1.1, exercises 1.1 to 1.4.

### The rhythm of a section

Each section follows the same rhythm: an **intuition**, a small example **worked by hand**, the **formal version** (with the proof when it sheds light), the **application** to the volume's data, the **pitfalls** and a **Key takeaways** callout. The chapters marked ➕ are **optional**: the rest of the volume does not depend on them.

### The code in this book

The book shows **very little code**: only to get a result with a library, or when the code is the subject. The formulas, the algorithms and the numerical checks behind the text are run **behind the scenes**: every number quoted was produced by a program. The workbook, on the other hand, contains the code in small steps.

### Simulated data, with the programmed truth

Almost all the data are **simulated** (script `build/risk_data5.py`, fixed seeds), from a mechanism that we know. At the end of a study, we **reveal the programmed truth** and compare it with what the estimation found. This does not replace real data: simulated data are **cleaner** than real ones (few hidden dependencies, no unplanned change of regime, no typing errors); the conclusions about method carry over, the numerical conclusions do not. Only one dataset is **real**: `credit_default.csv` (missed payments on credit cards, UCI source, CC0 license), used in the "detours through real data".

### Dated regulatory texts, and no advice

Chapter 4 presents regulatory frameworks (Basel, Solvency, IFRS 9 and 17, principles of Takaful). The **mechanisms** (the logic of the formulas, the aggregation of risks, the three pillars) are stable; the **parameters** (thresholds, coefficients, timetables) change. This book describes the state of the texts **as it was known at the time of writing (2026)**: every numerical parameter is given as an **illustrative example** and must be checked against the texts in force in your jurisdiction. **Nothing in this volume is legal, accounting, actuarial or financial advice.** The texts of one country are never presented as universal, and no national authority is named: the examples speak of "the supervisor" or "the central bank".

### What could not be checked

All the code in this volume runs (on an ordinary computer, with no graphics card and no network). Two limits are worth knowing. First, no human reviewer has read this volume from end to end: every number in the text has been compared with the output of the programs, but some clumsy wording probably remains. Second, the specialized libraries of actuarial science and finance (reserving, portfolio optimization, scoring libraries) **are not used**: we write the methods by hand, because that is the best way to understand them; in practice, you will often use specialized tools, once you have understood what they compute.
