# Chapter 3: Unsupervised Learning and Dimensionality Reduction

> "A clustering algorithm always returns clusters. The real question is not *how many*, it is *do they exist*?"

So far in this volume, every observation carried a **label**: the customer left or stayed, the order is fraudulent or not. We could therefore **check** a model by comparing its answers with the right answer. This chapter gives up that comfort. All we have are **features** describing the customers, and we ask the machine to **discover structure**: groups that look alike, directions that summarize the data, shorter representations.

The difficulty changes in nature. When there is no right answer to check against, how do we know that a result is **good**? This question runs through the whole chapter, and the answer comes down to one idea: we do not check an unsupervised result against the truth, we **put it through several tests** (internal consistency, comparison with structureless randomness, stability when the data are perturbed, usefulness for a decision) and see whether they agree.

> 🧭 **What Volume II already covered.** Principal component analysis (Volume II, section 3.1), factor analysis (section 3.2), k-means and hierarchical clustering (section 3.3) are presented there with their foundations: distance, Lloyd's algorithm, choosing the number of clusters with the elbow and the silhouette, and the warning "a method always returns clusters". We **will not redo them**: we go further, towards the rigorous **validation** of clusters, towards reduction methods that are not linear, and towards clustering methods that do not look for balls.

## The path through this chapter

- **3.1 Clustering and validation**: internal criteria (inertia, silhouette, Calinski–Harabasz, Davies–Bouldin, gap statistic), stability by resampling, external validation against a hidden truth, the role of scaling and of the choice of features, reading the clusters to make a decision.
- **3.2 Dimensionality reduction**: why reduce (the curse of dimensionality), a reminder of PCA and reconstruction, kernel PCA, truncated SVD, non-negative factorization, random projections and the Johnson–Lindenstrauss lemma, how many dimensions to keep.
- ➕ **3.3 DBSCAN, hierarchical clustering, Gaussian mixtures**: clusters that are not balls, "soft" clusters, the EM algorithm.
- ➕ **3.4 t-SNE and UMAP**: drawing high-dimensional data, and what these drawings have no right to say.

> 📒 **Practice.** The workbook chapter offers eight guided applications (end-to-end segmentation, the gap statistic, reducing handwritten digits, EM written by hand, t-SNE and UMAP…) and twelve exercises with solutions.

## The data of this chapter

Two datasets, of opposite kinds, run through the chapter.

- **The shop's customers** (`data/customers_ml.csv`, 12,000 customers, **simulated**). We keep seven behavioral features: `age`, `orders_12m`, `spend_12m` (as a logarithm, because it is very skewed), `recency_days`, `promo_share`, `email_open_rate` and `promos_received_12m`. The file also contains a variable `true_segment`: the **latent class** used to generate the behaviors (four types: occasional customers, loyal customers, bargain hunters, big spenders). We keep it **aside**, the way an examiner keeps the answer key: it will be used to judge the methods in 3.1.5, but no method sees it. In real life, this truth does not exist; here, it lets us measure what our criteria are worth.
- **The handwritten digits** (`load_digits` from scikit-learn, **real**, built into the library: 1,797 images of 8 × 8 pixels, hence 64 features, showing the digits 0 to 9 written by hand). It is a classic dataset for reduction methods, because we can **see** the observations and know which digit they represent.

```python hide
import sys, warnings
sys.path.insert(0, "build")
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from style import setup, save, BLUE, ORANGE, AQUA, VIOLET, RED, INK2, MUTED
setup()
from sklearn.preprocessing import StandardScaler
from sklearn.datasets import load_digits

c = pd.read_csv("data/customers_ml.csv")
cols = ["age", "orders_12m", "spend_12m", "recency_days", "promo_share", "email_open_rate", "promos_received_12m"]
X = c[cols].copy()
X["spend_12m"] = np.log1p(X["spend_12m"])              # very skewed amount: we work with its logarithm
Z = StandardScaler().fit_transform(X)                  # standardized features (mean 0, standard deviation 1)
digits = load_digits()
print("customers:", c.shape, "| features kept:", len(cols), "| digits:", digits.data.shape)
print("true_segment (shares):", (c["true_segment"].value_counts(normalize=True).sort_index().round(3)).to_dict())
```
<!--output-->
```text
customers: (12000, 24) | features kept: 7 | digits: (1797, 64)
true_segment (shares): {0: 0.384, 1: 0.296, 2: 0.196, 3: 0.124}
```
