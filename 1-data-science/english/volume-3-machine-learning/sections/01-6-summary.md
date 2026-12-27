## Chapter 1 summary

You can now:

- **frame** a machine learning problem: the row of the table, the **prediction date**, the target and the moment when it is known; tell the **loss** that the algorithm minimizes from the **metric** that guides the decision;
- **prove** why the training error is optimistic, and **split the data** into three roles (training, validation, test) with a suitable scheme (random, stratified, grouped, temporal);
- **spot and avoid data leakage**: a feature known only after the prediction date (the mirage of an AUC going from 0.89 to 0.92), preprocessing or feature selection outside the pipeline (an AUC of 0.88 on pure noise);
- **estimate** a performance by **cross-validation**: choose $k$ (5 or 10), make it stratified, grouped or temporal, and know that the **standard deviation across folds is not an error bar**;
- **decompose** the error into noise, squared bias and variance, **diagnose** underfitting and overfitting on a complexity curve and a **learning curve**, and draw the right remedies from them;
- **compare yourself with a baseline** (naive, business rule, simple model), **compare two models with an interval** (corrected $t$-test, McNemar, bootstrap), take the variability of the seeds into account, and open the test set only **once**;
- (optionally) **tune hyperparameters** (grid, random search, TPE with Optuna, early stopping) **without fooling yourself**, thanks to nested cross-validation.

The common thread of the chapter fits in one sentence: **a model is worth what its evaluation is worth**. On the same dataset, we can announce an AUC of 0.92 or 0.89 (leakage or not), an error of 3.5 or 7 (random or temporal validation), 0.66 or 0.53 (optimistic or honest tuning): the difference is not in the model, but in the **discipline**.

Chapter 2 brings the models: from logistic regression, seen again as an optimization problem, to **trees**, **random forests** and **gradient boosting**, which has established itself as the reference on tabular data. Each of them will be evaluated with the rules of this chapter.

> 📒 **Practice.** Workbook, chapter 1: applications 1.1 to 1.9 (data leakage, the lottery of the split, choosing $k$, time series, bias-variance, learning curves, rigorous comparison, hyperparameter search, nested validation) and exercises 1.1 to 1.12.
