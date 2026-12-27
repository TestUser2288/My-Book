# Key points

> "A model is worth what the way it was evaluated is worth."

This short chapter sets down the essentials of the volume, chapter by chapter, then the ideas that connect them. The **volume project** (a complete pipeline on a real dataset) and a **self-assessment** of forty questions are in the workbook.

> 📒 **Practice.** Workbook, volume project and self-assessment: eleven steps, from framing to the report, then forty questions with their answers.

## The key points, chapter by chapter

| Chapter | What you should take away |
|---|---|
| **1. The machine learning workflow** | A learning problem is framed by the **row of the table**, the **prediction date** and the **target**. We separate **training, validation and test**; we avoid **data leakage** (a variable known only after the prediction, a preprocessing step outside the pipeline). **Cross-validation** estimates the performance, but the standard deviation across folds is not an error bar. The error splits into **noise, bias² and variance**; we compare with a **baseline**, using **paired differences**, and we open the test set only **once**. ➕ Tuning the hyperparameters calls for a **nested** cross-validation. |
| **2. Supervised learning** | A model = a **family of functions**, a **loss**, an **algorithm**. A **tree** writes thresholds and interactions, but it is unstable; a **forest** averages decorrelated trees (variance $\rho\sigma^2+\frac{1-\rho}B\sigma^2$); **gradient boosting** is a gradient descent in the space of functions. On our data, the tree-based models beat logistic regression because the problem contains thresholds and interactions: **not because they are more sophisticated**. |
| **3. Unsupervised learning** | An unsupervised method **always returns a result**. We validate it with **several tests** (internal criteria, a reference without structure, stability, external truth if there is one). The scale and the choice of the variables decide the clusters. **Reducing is not neutral**: the reconstruction error is measured. ➕ t-SNE and UMAP preserve neighborhoods, not global distances. |
| **4. Features and imbalance** | **Whatever learns, learns on the training set, and on nothing else**: target encoding, imputation, scaling, selection and resampling live in a `Pipeline`. A simple model with good features can match a flexible model. When classes are imbalanced, **weights and resampling shift the probabilities without improving the ranking**; the **threshold is chosen from the costs**. |
| **5. Evaluation, calibration, interpretability** | A metric is worth only as much as the **decision** it serves: AUC to rank, **average precision** when the class is rare, **Brier** for probabilities, **costs** to decide. We **check the calibration** and repair it on a separate set. We **explain** (permutation, PDP/ICE, LIME, SHAP) without confusing the description of the model with causation. ➕ Fairness follows criteria that cannot all be met; conformal prediction gives a coverage guarantee. |
| **➕ 6. Anomalies** | Under extreme imbalance, **accuracy means nothing**; we evaluate with the average precision and an alert budget. Distances, densities, isolation forests and autoencoders detect different frauds; a supervised detector remains the best when labels exist. |
| **➕ 7. Recommendation** | We **rank** more than we predict ratings. **Popularity** is a formidable baseline; personalization (neighbors, factorization) adds a few points. The evaluation protocol, cold start and feedback loops matter more than the algorithm. |
| **➕ 8. Semi-supervised and active learning** | Neither one is a magic wand: each method rests on an **assumption about the data** that must be **measured** with the same label budget. A dataset labeled by active learning **is not representative**. |
| **➕ 9. Reinforcement learning** | Acting and learning cannot be separated: the data depend on the decisions. **Exploring has a price** (the regret); the **reward is the agent's specification**. |
| **Project (workbook)** | Frame → audit → split and set baselines → features → compare with uncertainty → tune → decide from the costs → calibrate → evaluate **once** → explain and audit fairness → report the limits. |

## Six ideas that run through the whole volume

> 💡 **The six ideas.**
> 1. **The training error is optimistic.** Only the error on data that the model has never seen says anything about the future.
> 2. **The test set is sacred.** Each time it influences a decision, it becomes a validation set.
> 3. **Data leakage is the most frequent and the most expensive mistake.** It is detected with one question: "*when is this value known?*"
> 4. **We beat a simple baseline first.** A richer model must justify its extra complexity with a gain that is *measured, with its uncertainty*.
> 5. **The metric must match the decision.** The AUC, the accuracy and the 0.5 threshold answer three different questions; the right one is often in dollars.
> 6. **Interpretability and fairness are part of the evaluation.** A model that we cannot explain, or that treats some groups badly, is not finished.

## And now?

You now know how to **build, evaluate and explain** a predictive model rigorously. **Volume IV: Advanced and Modern Topics** extends this work to deep neural networks, natural language processing and language models, and distributed computing on large volumes of data. These methods change the scale and the raw material, not the standards: everything you have learned here about **validation**, **data leakage**, **calibration** and **interpretability** remains essential there, and is often harder to apply.

> ✅ **Key takeaway, quite simply.** The model is only one step. What makes a machine learning project good is the rigor with which we asked the question, split the data, measured the error and said honestly what we do not know.
