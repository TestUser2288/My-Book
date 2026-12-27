## Chapter 6 summary

You can now:

- **distinguish** point, contextual, and collective anomalies, and **not confuse** an anomaly (a statistical fact) with a fraud (a business fact);
- **explain** why supervised learning is rarely enough (extreme imbalance, delayed labels, an adversary who adapts, brand new frauds, biased labels) and when it remains the best choice;
- **evaluate a detector under extreme imbalance**: accuracy is misleading (99.19% for a useless detector), Bayes' theorem explains why precision is low, the **precision-recall curve** and the **AP** replace the ROC curve, and the **alert budget** and the **cost** set the threshold;
- **use the z-score** and its **robust** version (median, MAD with its constant 1.4826, zero-MAD pitfall), the **Mahalanobis distance** ($\chi^2$ distribution, masking, MCD), the **distance to the nearest neighbors**, and the **LOF** (local density);
- **understand the isolation forest**: path length, score $s=2^{-E[h]/c(n)}$, subsampling, and why the contamination is an operational choice;
- **build an autoencoder** with `scikit-learn`, knowing that **it is equivalent to PCA when it is linear**, that its capacity must be constrained, that a single network is unstable, and that a committee of networks stabilizes it;
- **compare** several detectors **honestly**: a labeled validation set for tuning, the test set only for judging, and a healthy distrust of naive combinations, which do not necessarily beat their best member.

The common thread of the chapter is the same as that of the volume: **rigorous evaluation matters more than a sophisticated model**. The distances and densities of section 6.2 are old ideas that compete with recent methods; the autoencoder, the most modern one, came out ahead only because we tuned it on a validation set and averaged it over several seeds. On a problem where mistakes cost money, the right question is never "what is the best algorithm?", but "*how much money do we save for a given checking budget, and how do we know it without fooling ourselves?*".

> 📒 **Practice.** Workbook, chapter 6: applications 6.1 to 6.6 and exercises 6.1 to 6.12.

Chapter 7 (also supplementary) changes the problem: instead of flagging what is strange, the task is to **recommend** to each customer the products they will like, based on the purchases of all customers.
