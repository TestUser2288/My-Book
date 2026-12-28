## Chapter 1 summary

You can now:

- **frame** a credit score: population, definition of default, observation and performance windows, samples, and the safeguard against data leakage (keep only what is known on the application date);
- **build a scorecard**: cut into bins, compute the **WOEs** (by hand on an example), estimate a logistic regression, write the result in **points** with a base score and a PDO, read a scorecard and explain a refusal by its **reasons**;
- **measure the effect of declined applications**: a scorecard built only on accepted applicants announces 4.4% defaults when the population that applies has 6.0%;
- **compare** a scorecard, a raw logistic regression and monotonic boosting on a test sample, with paired intervals, and understand **why** (the shape of the effects, revealed by the programmed truth);
- **measure** a score: AUC, **Gini = 2·AUC − 1** (proved with the CAP curve), **KS**, table of cutoffs, bootstrap interval, **PSI**, calibration by rating (binomial test, Hosmer–Lemeshow) and its limits when the economic cycle correlates defaults;
- (optionally) **judge a binning**: IV (a symmetrized Kullback–Leibler divergence), monotonic merging, rare bins, informative missing values, suspicious IV;
- (optionally) **put a figure on an expected loss**: 12-month and lifetime PD, LGD (U-shaped, hard to predict individually), CCF and EAD, **three IFRS 9 stages**, weighted macroeconomic scenarios and the convexity effect;
- (optionally) **estimate a migration matrix**, see the economy distort it, compute a PD over several years with a matrix power, **test** Markov and note the limits of homogeneity and of continuous time.

The chapter put numbers on ideas that often remain slogans:

| Question | What we measured |
|---|---|
| Performance of the scorecard (test set) | AUC 0.771 [0.752, 0.791], Gini 0.542, KS 0.406 |
| Scorecard against raw logistic regression | +0.010 of AUC, paired interval [+0.001, +0.018] |
| Scorecard against monotonic boosting | −0.002 of AUC, within the noise; ceiling (true shapes): 0.777 |
| Acceptance policy at 560 points | 78% of applications accepted, 3.1% defaults among the accepted |
| Scorecard built on accepted applicants only | AUC 0.716 instead of 0.771; announced PD 4.4% for an actual 6.0% |
| Influx of young borrowers | PSI of the score 0.129, of age 0.246; the scorecard stays calibrated (8.7% announced, 8.9% observed) |
| Binomial test, 80 quarters | 65 rejections; with an asset correlation of 3%, it wrongly rejects 85% of the time |
| Real dataset (credit card) | AUC 0.728 (all numbers), 0.768 (status as categories), 0.791 (boosting) |
| IV of a noise feature | 0.055 on development, −0.016 on test (100 bins) |
| Job tenure | IV 0.258 with missing values in a separate bin, 0.163 after imputation |
| LGD | mean 46% (61% with no security, 27% with a personal guarantee); $R^2$ of 0.22, ceiling included |
| EAD of a revolving line | mean CCF 0.40; EAD underestimated by 39% if we ignore future draws |
| IFRS 9 expected loss | \$7.6M (2.5% of \$302M); \$10.8M when weighting three scenarios, 43% more |
| Migration in recession | PD of the middle ratings multiplied by 2.5 to 3.9 |
| 5-year PD of rating 5 | 17.0% (estimated matrix), 13.3% (neutral matrix), 10.8% (cohort observed before the recession) |

The common thread of the chapter fits in one sentence: **a credit score is odds written in points, and its value is measured with indicators that answer different questions** (does it rank well, is it calibrated, is it stable, with what uncertainty). Each time we compared models, sophistication brought less than the **shape of the effects** and the **quality of the data**; each time we translated a score into dollars, the assumption about the economy weighed more than the model.

> 🧭 **In practice: a checklist for a credit score.**
> 1. The population, the definition of default and the windows are written down (1.1.2).
> 2. No feature is later than the application date; no IV is abnormally high (1.4.4).
> 3. The bins hold enough people, are justified, and are monotonic when economics demands it (1.1.3, 1.4.3).
> 4. Declined applications are discussed: is the sample representative of the applicants (1.1.7)?
> 5. Gini, KS and AUC are given **with their interval**, on a test sample (1.3.5).
> 6. Calibration is checked by rating, with a test that takes correlation into account (1.3.7).
> 7. Stability is monitored (PSI of the score and of the features, 1.3.6).
> 8. The reasons for refusal can be read from the scorecard (1.2.6).
> 9. The PD feeds an expected loss with documented LGD, EAD and scenarios (1.5).

The next chapter changes trade, not logic: **insurance**. A mutual insurer does not lend, it **promises** to pay claims; its risk is the **frequency** and the **cost** of these claims, which we model separately and turn into a **price** (a tariff) and into **reserves**, a path parallel to that of the PD, the LGD and the EAD.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.8 (full scorecard, reject inference, model comparison, performance and stability, WOE and monotonic merging, LGD and CCF, IFRS 9 expected loss, migration matrix) and exercises 1.1 to 1.14.
