## Chapter 3 summary

You can now:

- **judge a partition without a right answer**: internal criteria (inertia, silhouette, Calinski–Harabasz, Davies–Bouldin), comparison with a **structureless reference** (silhouettes compared, gap statistic, and why the choice of reference matters), **stability** by subsampling, **adjusted Rand index** and normalized mutual information when a truth exists, and above all the **usefulness** of the clusters for a decision;
- spot what decides the result before the algorithm does: the **scaling** of the features (an ARI of $0.49$ falls to $0.08$ without standardization) and the **choice of features**;
- explain the **curse of dimensionality** (the relative spread of the distances shrinks like $1/\sqrt d$) and choose a reduction method: **PCA** (reconstruction error = one minus the variance kept, Eckart–Young theorem), **kernel PCA** for nonlinear structure, **truncated SVD** for sparse data, **NMF** for readable parts, **random projections** and the **Johnson–Lindenstrauss** lemma;
- set the number of dimensions by **downstream usefulness**, checked by cross-validation;
- (optionally) use **DBSCAN** (dense clusters, explicit noise, a single radius $\varepsilon$), the **linkages** of hierarchical clustering (single linkage recovers elongated shapes), and **Gaussian mixtures** estimated by **EM** (probabilistic memberships, BIC);
- (optionally) draw high-dimensional data with **t-SNE** and **UMAP**, measure their **trustworthiness**, and **avoid reading** distances between groups, sizes and fine shapes.

Three messages to keep in mind. **An unsupervised result is validated by several tests that agree**, never by a single number. **A method always returns a result**: the structureless reference is your best safeguard. And **reducing is not neutral**: its effect is measured, not assumed.

Chapter 4 returns to **supervised models** from the most concrete angle: the features. Before training a model, we have to encode them, scale them, create them, select them, and deal with imbalanced classes. Many of the gains in machine learning are made there.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.8, exercises 3.1 to 3.12.
