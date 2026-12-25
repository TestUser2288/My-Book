# Key points

> "You only really know something when you can explain it to somebody else without looking at your notes."

This short last chapter **sets down the essentials** of each chapter in a few lines, so that you can come back to them. The checking happens in the workbook: an end-to-end project and thirty self-assessment questions with their answers.

## The key points, chapter by chapter

| Chapter | What you should take away |
|--|----------|
| **1. Mathematics** | A vector is a list of numbers *and* an arrow; a matrix **transforms** space. Eigenvalues say how much a direction is stretched, and the SVD gives the best simplified approximation of a table. The derivative measures a rate of change, the **gradient** points toward the steepest ascent: to optimize, we **go down** the opposite way. Computers calculate with approximations (`0.1 + 0.2 ≠ 0.3`): we compare with a tolerance. |
| **2. Probability** | A probability measures uncertainty; **Bayes' formula** updates a belief when we observe a fact (and an alert about a rare event is often a false alarm). **Distributions** (Bernoulli, binomial, Poisson, normal…) are models; the expected value and the variance summarize them. The **law of large numbers** says that the mean converges; the **central limit theorem** says how it fluctuates (as $\sigma/\sqrt n$). |
| **3. Statistics** | **Draw before you compute.** An estimator is judged on its bias and its variance. A **confidence interval** quantifies uncertainty; a **p-value** is *not* the probability that the hypothesis is true; "significant" is not "important". Testing several times calls for a **correction** (Bonferroni, Holm, Benjamini-Hochberg). The bootstrap and permutation tests work without assuming a distribution. |
| **4. Programming** | Python for everything, R for comparison. A **good data structure** (dictionary, set) beats a faster calculation. **Vectorize** with NumPy and pandas instead of looping. A chart answers **one question** and does not lie (honest axes). An automatic test is a safety net. |
| **5. SQL** | A **relational** database splits information into tables linked by keys. `WHERE` filters rows, `HAVING` filters groups. `LEFT JOIN` keeps the rows without a match, `NULL` is tested with `IS NULL`. **Window functions** compute without collapsing the rows; **CTEs** give each step a name. Normalizing avoids redundancy and inconsistencies. |
| **6. Tools** | **Git** keeps the history and lets you experiment without risk (branches). A **notebook** mixes code and text, but hides a state: *Restart & Run All* before sharing. The **command line** assembles small tools; a **virtual environment** and a `requirements.txt` make the analysis reproducible. |
| **Project (workbook)** | The full cycle: **question → data checks → description → rigorous comparison or relationship → cautious conclusion → reproducibility**. |

## Three ideas that run through the whole volume

1. **Data vary**: a figure computed on a sample is an estimate, never the truth (chapters 2 and 3).
2. **A correct calculation is not a correct conclusion**: you must check the assumptions, draw, check the data, and tell association from causation (chapters 3 to 5 and the project).
3. **What is not reproducible does not exist**: fixed seeds, versioned code, a documented environment (chapters 4 to 6).

> 📒 **Practice.** Workbook, chapter 7: the volume project (a complete study of the shop, from the question to the report) and the thirty self-assessment questions with their solutions and grid.

## And now?

Volume I has given you the **foundation**. It deliberately contains no "fashionable" model: those require precisely the basics you have just acquired. In **Volume II: Statistical Modeling**, you will learn to **model**: linear regression (the least squares line from the workbook project, extended to several variables), generalized linear models, time series (the seasonality of sales, handled properly at last), survival analysis and Bayesian statistics.

> 💡 **A piece of advice for what comes next.** Do not start Volume II blaming yourself for not remembering everything in Volume I: nobody remembers everything. Remember **where to look**. Keep this book within reach, and come back to it each time an idea (a p-value, a join, a gradient) returns in a new context. That is how, by coming back, the foundations become solid.

> ✅ **Key takeaway, quite simply.** Data science is a craft: simple mathematics, clean code, plenty of common sense, and method. You now have the moves. All that remains is to repeat them.
