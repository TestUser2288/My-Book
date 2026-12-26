# Chapter 3: Multivariate Analysis

> "One variable, you look at it. Two variables, you link them.
> Twenty variables, you have to learn to **summarize** them."

Chapters 1 and 2 had one thing in common: a variable **to explain** (spending, repurchase, number of orders) and some **explanatory** variables. Here the scene changes. We no longer have a response variable: we have **a table of variables**, and the question is "what does this table contain?". Which variables say the same thing? Can we replace them with two or three indicators that keep the essentials? Do customers fall naturally into families? This is called **multivariate analysis** or, in the vocabulary of machine learning, **unsupervised** learning: we look for structure without any "right answer" to guide the search.

The owner has been asking these questions without knowing it. She sent her customers a short questionnaire with eight questions, and now has eight columns of ratings that look very much alike: "Customers who like the quality of the vases also like the quality of the scarves, don't they?" She would like **one or two numbers per customer** rather than eight. And she would also like to know whether her 2,000 customers form "types" (the occasional ones, the loyal ones, the big spenders) that she should talk to differently.

## The path through this chapter

- **3.1 Principal component analysis (PCA)**: the leading technique for **summarizing** correlated numerical variables. We will build it by hand on five customers, prove it properly (it is an optimization problem, with the eigenvalues of Volume I), then apply it to the questionnaire.
- **3.2 Factor analysis**: a neighboring but different model. PCA **summarizes**; factor analysis **explains** the correlations by hidden causes (the "factors"), such as the quality of service. We will learn to estimate them, to rotate them, and to check whether we recover what the simulation had programmed.
- **3.3 Clustering**: **k-means** and **hierarchical clustering**, with their pitfalls, and an honest segmentation of the shop's customers.
- ➕ **3.4 Correspondence analysis (CA and MCA)**: the equivalent of PCA for **categorical variables** (channel, city, age group).
- ➕ **3.5 Discriminant analysis**: when the groups are known in advance and we look for the best boundary between them; the link with the logistic regression of section 2.2.
- **The chapter summary**, then, in the **workbook**, the solved exercises and the guided applications.

> 📒 **How to work with this chapter.** The book explains each method with an example computed by hand, then shows its result on the data (numbers and figures). The algorithms of this chapter are short: the workbook (chapter 3) has you write them **yourself** in NumPy before using `scikit-learn`, then compares the two. If your version and the library's give the same numbers, you have understood the algorithm. One piece of advice: for each figure, **predict what you are going to see** before reading the caption.

> 🧭 **What you need to have in mind from Volume I.** The chapter relies on eigenvalues and the singular value decomposition (Volume I, sections 1.1.3 and 1.1.4), on covariance and correlation (Volume I, sections 2.3 and 3.1.7) and on Lagrange multipliers (Volume I, section 1.3.5). If these notions are hazy, reread them first: PCA is, at heart, just a direct application of them.

> 📦 **The data.** Two files from the `data/` folder, **entirely simulated**:
>
> - `satisfaction_survey.csv`: 1,212 respondents (60% of the customers, drawn at random) and their eight ratings from 1 to 5, `q1` to `q8`. The first four are about the **products** (quality, finish…), the last four about the **service** (delivery, packaging…).
> - `customers.csv`: the 2,000 customers, with age, acquisition channel, number of orders, average order value, annual spending and tenure (the length of the relationship).
>
> Since the data are simulated, we will know **the truth**, and we will reveal it at the end of each study to judge the quality of our methods. In real life this truth is never available: that is precisely what makes the methods of this chapter hard to validate, and what calls for the caution we will practice on every page.

```python hide
# regenerates the figures of the chapter (script build/fig_ch03.py): they are thus checked by `make check`
import subprocess, sys
subprocess.run([sys.executable, "build/fig_ch03.py"], check=True)
```
