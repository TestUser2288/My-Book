## Chapter 7 summary

You can now:

- **frame** a recommendation problem as a **ranking** problem (and not as rating prediction), tell **explicit** from **implicit** feedback, and avoid mistaking an empty cell for a refusal;
- work with the **sparse interaction matrix** and **cosine similarity** (for binary purchases, $\cos(i,j)=n_{ij}/\sqrt{n_in_j}$);
- build two **baselines** to beat, **popularity** and **content-based filtering**, and explain why the first is so hard to outdo;
- write a **neighborhood collaborative filter** (customers or products), **center** it when ratings are available, protect it with **shrinkage** and tune its neighborhood on the validation set;
- explain **matrix factorization** $R\approx PQ^\top$, its **regularized** least squares objective, the **SGD** and **ALS** algorithms, the **confidence weighting** of implicit feedback and the place of **truncated SVD** as a baseline;
- **evaluate a ranking** with precision@k, recall@k, hit rate@k, MAP@k and NDCG@k, compare methods with **paired confidence intervals**, and look beyond accuracy (**coverage**, **novelty**, **diversity**);
- recognize the pitfalls specific to recommendation: the **random split**, which inflates the results when the data are dated, the **cold start** (new customer, new product) and the **feedback loop** between recommendations and purchases.

One message to remember: **on this catalog, a very simple method (popularity) already does almost everything, and personalization adds only a few points**, measurable only with a rigorous protocol. Most of the time, the bulk of the work on a recommender system is not the algorithm, but the quality of the evaluation, the handling of cold start, and the exploration that sustains the data it feeds on.

> 📒 **Practice.** Workbook, chapter 7: applications 7.1 to 7.9 and exercises 7.1 to 7.12.

The next chapter of the volume (chapter 8, also optional) turns the problem around: when **labels** are missing or expensive to obtain, how do we learn from few labeled examples, and which ones should we ask for first?
