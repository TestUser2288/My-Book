## Chapter 5 summary

You can now:

- **choose the right measure**: accuracy compared with the "majority class" model, precision, recall, $F_\beta$ and MCC for a decision with a threshold; the **AUC** (the probability that a positive is ranked above a negative) and the **average precision** to judge a score, the latter being the only one of the two that sees the prevalence; the **log loss** and the **Brier score** to judge probabilities; MAE, RMSE, $R^2$ and the pinball loss in regression, avoiding the MAPE when the target contains zeros;
- **turn a score into a decision** through the costs, with the threshold $t^\star=c/(sV)$, and read the **gain** and the **lift** when you think in terms of budget;
- **check the calibration** of a model with a reliability diagram, understand why forests are underconfident, overfitted boosting overconfident and why class weights shift the prevalence, and **repair** it with Platt scaling, isotonic regression (both on a separate set) or the exact correction of a prevalence shift;
- **explain a model**: permutation importance (and its trap with correlated features), PDP and ICE, LIME (and its instability), **Shapley values** and SHAP, with the efficiency property that decomposes each prediction exactly; and use interpretability to **flush out a data leak**;
- (optionally) **audit the fairness** of a model by group, understand that recall, precision and false alarms cannot all be equalized at once when the base rates differ, and not confuse removing a sensitive variable with removing the bias;
- (optionally) **quantify uncertainty** with conformal prediction: a coverage guarantee that holds in finite samples for any model, but marginal, not conditional.

One thread runs through the chapter: **a metric, a threshold or an explanation is worth only as much as the question it is attached to**. The AUC that pleases the data scientist, the accuracy that reassures the client and the 0.5 threshold that everyone has always used answer three different questions; none of them is "the" question of the owner, which is in dollars.

The complementary chapters that follow apply these tools to particular problems: anomaly and fraud detection (chapter 6, where the positive class is extremely rare, and so where the precision-recall curve is king), recommender systems (chapter 7), semi-supervised and active learning (chapter 8) and reinforcement learning (chapter 9).

> 📒 **Practice.** Workbook, chapter 5: applications 5.1 to 5.10 and exercises 5.1 to 5.14.
