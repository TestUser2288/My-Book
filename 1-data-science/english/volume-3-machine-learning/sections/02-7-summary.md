## Chapter 2 summary

You can now:

- **describe** a supervised model by its three ingredients (family of functions, loss, algorithm), understand why we replace the 0-1 cost with a convex surrogate (logistic, hinge), and **compute by hand** one step of gradient descent;
- explain why gradient descent and penalties require **scaled** features, and see the $\ell_2$ or $\ell_1$ penalty as a **constraint** (disk or diamond);
- **build a tree** by hand (Gini impurity or entropy, best threshold, gain), tune it (depth, leaf size, cost-complexity pruning) and say **what it can write** (thresholds, interactions) and **what makes it fragile** (instability);
- prove that the **variance of an average** of correlated predictions is $\rho\sigma^2+\frac{1-\rho}B\sigma^2$, deduce **bagging** and **random forests** from it, use the **out-of-bag** error, and **be wary of impurity importance**;
- see **gradient boosting** as a gradient descent in the space of functions (pseudo-residual $-\partial\ell/\partial F$), compute an **XGBoost** leaf value and split gain by hand, tune the learning rate and the number of trees with **early stopping**, and take advantage of the native missing values and categories of **LightGBM**;
- **compare** several families on the same data with a **paired difference** and its uncertainty, while keeping a simple baseline;
- (optionally) understand the **margin** and the **kernel** trick of SVMs, the **curse of dimensionality** of k-NN, the independence of **naive Bayes**, CatBoost's **ordered encoding** and **stacking without leakage**.

On churn, the ranking we obtained is the following, in AUC on the test set:

| Model | AUC |
|---|---|
| Logistic regression (baseline) | 0.866 |
| Tuned decision tree | 0.885 |
| Random forest | 0.896 |
| Gradient boosting | 0.903 |

Three lessons go beyond this chapter. **A richer model is not always better**: the advantage of trees here comes from the thresholds and interactions of the problem, and would not have appeared on smooth data. **Evaluation matters more than the algorithm**: untouched test set, cross-validation inside the training set, paired comparisons, a baseline. Finally, **every time we reuse labels** (target encoding, stacking), data leakage lies in wait.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.10 and exercises 2.1 to 2.12.

Chapter 3 leaves the world of labels: what can we learn from customers when we do not know what we are looking for? Chapter 4 will return to the preparation of features (encoding, scaling, imbalance), and chapter 5 to the detailed evaluation of models (calibration, interpretability), which we have only touched on here.
