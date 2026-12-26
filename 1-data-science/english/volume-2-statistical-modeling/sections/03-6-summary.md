## Chapter 3 summary

You can now:

- **summarize** a table of numerical variables with a **PCA**: write it as the diagonalization of the covariance matrix (or the SVD of the centered table), choose between covariance and correlation (**standardize** when the units differ), choose the number of components (scree plot, Kaiser, **parallel analysis**), read loadings, scores and biplot, and measure what is lost (the sum of the discarded eigenvalues);
- tell PCA, which **summarizes**, from **factor analysis**, which **models** the correlations with hidden factors ($\Sigma=\Lambda\Lambda^\top+\Psi$); estimate, **test the fit**, choose the number of factors, **rotate** the axes (varimax) without changing the fit, and build measurement scales (Cronbach's alpha);
- **group without labels**: **k-means** (Lloyd's algorithm, k-means++, local minimum), **hierarchical clustering** (linkage criteria, dendrogram); **choose $k$** (elbow, silhouette) and above all **check that there are clusters** (silhouette, stability by bootstrap and ARI);
- (optionally) extend the idea to **categorical variables** with **correspondence analysis** (SVD of the standardized residuals, inertia $=\chi^2/n$) and **MCA**;
- (optionally) move from unknown groups to known groups with **discriminant analysis**: Bayes' rule with Gaussian classes, LDA (linear boundaries) and QDA, the link with **logistic regression**, Fisher's projection.

One idea runs through the whole chapter: **a descriptive method always returns a result**, even on noise. An axis, a factor, a cluster or a map is worth something only when it comes with its **diagnostics** (shares of inertia and parallel analysis, goodness-of-fit test, silhouette and stability, a chi-squared test before reading a map).

Chapter 4 changes horizon: after "cross-sectional" data (a snapshot of customers) come **time series**, where the order of the observations matters and the memory of the past becomes the main source of information. The shop's monthly sales, from 2016 to 2025, are waiting for us there.

> 📒 **Practice.** Workbook, chapter 3: applications 3.1 to 3.5 and exercises 3.1 to 3.14, all with solutions.
