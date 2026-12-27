## Chapter 4 summary

You can now:

- **prepare the features according to the model**: encode a categorical feature (one-hot, ordinal, frequency, target), scale (standardization, min-max, robust, quantile) when the model compares distances or penalizes coefficients, correct skewness (logarithm, Box-Cox, Yeo-Johnson) when it really helps, and **know that trees do not need any of this scaling**;
- **use target encoding without leakage**: out-of-fold computation and smoothing, and why the naive computation turns noise into "signal" (AUC of 0.678 in training, 0.510 on the test set);
- **handle missing values** by understanding their mechanism (MCAR, MAR, MNAR, structural), add a **missingness indicator** when being missing is informative, and never impute before the split;
- **assemble a `Pipeline`** with `ColumnTransformer`, so that everything that is learned is learned on the training folds only;
- **build business features** (ratios, rates, RFM, situation indicators, interactions, cyclical features), **discover thresholds on the training set**, and understand that a simple model equipped with the right features can match a flexible one (AUC of 0.900 for the enriched logistic regression, the same as boosting);
- **spot data leakage** with the question "when is this value known?": no statistic detects it for certain;
- **deal with imbalanced classes**: never judge on accuracy, read precision, recall and PR-AUC, understand that **weights and resampling shift the probabilities and the threshold** without improving the ranking, and choose the **threshold from the costs** ($s^\star=\frac{c_{FP}}{c_{FP}+c_{FN}}$) on out-of-fold predictions;
- (optionally) **compare the selection methods** (filter, wrapper, embedded), prefer **permutation** importance, and **put the selection inside the cross-validation**; **use SMOTE and its variants** in a pipeline, knowing that it does not always improve things, and that applied before the validation it produces absurd scores.

The common thread of the chapter fits in one sentence: **what learns, learns on the training set, and only there**. Target encoding, imputation, scaling, choice of thresholds, feature selection, resampling: six ways to cheat inadvertently, which the `Pipeline` and cross-validation make impossible when they are used properly.

Chapter 5 takes up the question that concludes all modeling: **how do we judge a model, trust it and explain it?** Metrics suited to the problem, calibration of probabilities, interpretability (permutation importance, SHAP, LIME), then fairness and uncertainty.

> 📒 **Practice.** Workbook, chapter 4: applications 4.1 to 4.8 and exercises 4.1 to 4.14.
