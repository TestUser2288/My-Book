# Chapter 7: ➕ Recommender Systems

> "Show each person the few products, out of thousands, that they have a real chance of liking: here is a prediction problem whose right answer exists only in the future."

> 🧭 **Supplementary chapter.** This chapter is entirely optional: chapters 1 to 5 can be read and understood without it. It is for readers who want to see how the ideas of this volume (honest validation, baselines, factorization, evaluation) play out in a problem that is neither a classification nor a regression: **ranking products for each customer**.

When the owner opens the home page of her online shop, she would like each visitor to see first the products they are most likely to buy. She has no "customer to retain" variable to predict, as in chapter 2: she has a **purchase history** and a trickier question, "out of the 150 products in the catalog, which ones should I show to *this* customer, and in what order?".

This is the problem of **recommendation**. It is more open-ended than it looks: all we have is purchases (never a "no, this product does not interest me"), most of the cells of the customers × products table are empty, popular products crush the others, and the recommendations themselves change future purchases. The volume has given us the tools to tackle it: a rigorous way of evaluating (chapter 1), baselines to beat (section 1.4), regularization (section 2.1), and a matrix factorization (the singular value decomposition of Volume I, section 1.1.4, and the PCA of Volume II, section 3.1).

## The path through this chapter

- **7.1 Interaction data and simple baselines**: what we really observe, the interaction matrix, and two first methods that need no sophisticated learning: **popularity** and **content-based filtering**.
- **7.2 Collaborative filtering**: "people who bought what you bought also bought…". The **neighborhood** methods, between customers and between products.
- **7.3 Matrix factorization**: summarizing each customer and each product by a few **latent factors**, learned by minimizing a regularized error; the case of **implicit** purchases.
- **7.4 Evaluation and cold start**: how to measure a ranking, why a random split can mislead, what recommendations are worth for a **new customer** or a **new product**, and why recommendations alter the very data that will be used to improve them.

> 💡 **The common thread of the chapter.** At every step, the same question: *compared with what?* A "personalized" recommendation is only of interest if it does better than showing everyone the best-selling products. We will see that, on the shop's data, this very simple baseline is surprisingly hard to beat.

## The data and the protocol

We use two of the shop's files (simulated, like all those of this volume except the credit card data): `data/interactions.csv` (who bought what, and how many times) and `data/products_ml.csv` (the category and price of each product, and whether it is "new").

```python hide
import sys
sys.path.insert(0, "build")
import numpy as np
import pandas as pd
import scipy.sparse as sp
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import style
from tools_ch07 import *

style.setup()
BLUE, ORANGE, AQUA, VIOLET, RED, MUTED = style.BLUE, style.ORANGE, style.AQUA, style.VIOLET, style.RED, style.MUTED
inter, prod, R = load()
n_per_customer = np.asarray(R.sum(axis=1)).ravel()
n_per_product = np.asarray(R.sum(axis=0)).ravel()
print(R.shape, R.nnz, f"{R.nnz / (R.shape[0] * R.shape[1]):.4f}")
print("customers with no purchase:", int((n_per_customer == 0).sum()), "| with at least 5 purchases:", int((n_per_customer >= 5).sum()))
print("share of rows with purchases > 1:", round((inter.purchases > 1).mean(), 3), "| rows with a rating:", round(inter.rating.notna().mean(), 3))
print("products:", prod.category.value_counts().sort_index().to_dict(), "| new:", int(prod.is_new.sum()))
d = split(R, seed=7)
print("customers evaluated:", len(d["users"]), "| purchases: training", d["R_train"].nnz, ", validation", d["val"].nnz, ", test", d["test"].nnz)
```
<!--output-->
```text
(3000, 150) 27687 0.0615
customers with no purchase: 19 | with at least 5 purchases: 2365
share of rows with purchases > 1: 0.332 | rows with a rating: 0.249
products: {'A': 44, 'B': 44, 'C': 31, 'D': 31} | new: 26
customers evaluated: 2365 | purchases: training 17177 , validation 3987 , test 6523
```

The table contains **3,000 customers** and **150 products**; in all, the customers made **27,687** distinct purchases (a customer-product pair counts once, however many units were bought). Of the 450,000 possible cells of the table, only **6.2%** are filled: this is what we call a **sparse** matrix.

To evaluate the methods honestly, we apply the rule of chapter 1 from the start: three datasets, separated **before** looking at anything.

- For the evaluation, we keep only the customers with at least **5 purchases**: there are **2,365** of them.
- For each one, we set aside at random about **25%** of their purchases: these are the purchases of the **test set**, which nobody will look at before the end (**6,523** purchases in all).
- Of the remaining purchases, we set aside about **20%**: this is the **validation set** (**3,987** purchases), which will be used to choose the hyperparameters.
- Everything else, **17,177** purchases, forms the **training set**. Customers with fewer than 5 purchases stay in the training set, but are not evaluated.

So a method receives the training purchases and produces, for each evaluated customer, a **ranking** of the products they have not bought yet; we then look at how far the held-out purchases show up at the top of the list. The exact metrics are defined in 7.4.1; in the meantime, remember the idea: the higher the hidden purchases climb in the ranking, the better the model.

> ⚠️ **A limitation to know from the start.** These data contain **no dates**. So we cannot separate "the past" from "the future", as we would in a real project, and we remove purchases at random, customer by customer. We will see in 7.4.3, on a simulation where time exists, how much this choice can flatter the results.

> 📒 **Practice.** Workbook, chapter 7: application 7.1 rebuilds the interaction matrix, popularity and content-based filtering step by step, and the setup of the workbook chapter presents the evaluation protocol.
