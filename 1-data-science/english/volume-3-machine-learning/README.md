# Volume III: Machine Learning

*From the workflow to interpretable models.* English edition, the main version of the series: a book (275 pages) and an exercises and applications workbook (185 pages). The French version is in `../../french/volume-3-apprentissage-automatique`.

- `sections/`: source of the book. `workbook/`: source of the exercises and applications.
- `book/`: generated files (assembled Markdown and PDFs). Do not edit by hand.
- `build/`: scripts. `figures/`: charts. Terms and names follow `../GLOSSARY.md`.
- `data/`: datasets, generated with fixed seeds by `build/shop_data3.py`. The one **real** dataset, `credit_default.csv`, is downloaded once by `build/download_credit.py` (UCI source, CC0 license).

Commands: `make check` reruns all the code without writing anything and reports differences (0 errors expected), `make pdf` assembles `book/` and builds both PDFs, `make help` lists the rest.

**Contents**

| Chapter | Topics |
|---|---|
| Introduction | statistics or machine learning?; map of the volume; data and environment |
| 1. The method | problem framing, data splitting, cross-validation, bias and variance, baselines and rigor; ➕ hyperparameters |
| 2. Supervised learning | linear and logistic models, trees, forests, gradient boosting (XGBoost, LightGBM); ➕ SVM, k-NN and naive Bayes, CatBoost and stacking |
| 3. Unsupervised learning | validating a clustering, dimensionality reduction; ➕ DBSCAN and Gaussian mixtures, t-SNE and UMAP |
| 4. Features and class imbalance | encoding, scaling, missing values, feature creation and selection, imbalanced classes; ➕ selection methods, SMOTE |
| 5. Evaluation, calibration, interpretability | metrics, calibration, permutation, PDP, LIME, SHAP; ➕ fairness, conformal prediction |
| ➕ 6. Anomalies and fraud | robust z-score, Mahalanobis, k-NN and LOF, isolation forest, autoencoders |
| ➕ 7. Recommendation | popularity, neighborhoods, matrix factorization, evaluation, cold start |
| ➕ 8. Semi-supervised and active learning | self-training, label propagation, active learning |
| ➕ 9. Reinforcement learning | Markov decision processes, bandits, Q-learning, a look at deep methods |
| Closing pages (book) | key points |
| Workbook | exercises and applications for every chapter; a project on **real** data (credit default risk); 40 self-assessment questions |
