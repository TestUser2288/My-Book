# Chapter 8: ➕ Semi-Supervised and Active Learning

> 🧭 **Additional chapter.** This chapter is entirely optional: chapters 1 to 5 can be read and understood without it. It is for anyone who runs into a very common practical problem: **plenty of data, but very few labels**.

> "Data comes in floods; labels are paid for drop by drop."

Throughout this volume, we have assumed that each row of the table came with its **answer**: did this customer leave or not, does this image show a 3 or an 8, is this order a fraud. In real life, that answer often has a **price**:

- to know whether a customer has left, you have to **wait** three months, or call them (a few dollars per call);
- to know whether an image shows a given digit, or a given defect on a product, a **human** has to look at it;
- to know whether an order is fraudulent, you need an **investigation**.

The shop has tens of thousands of rows of *raw* data (customers, images, orders) but only a few dozen *labeled* rows. Two families of methods respond to this situation, with two different questions:

| | **Question asked** | **What to remember** |
|---|---|---|
| **Semi-supervised learning** | "Can the **unlabeled** data I already have help me learn better from few labels?" | make use of what you have **for free** |
| **Active learning** | "If I can only pay for $b$ labels, **which ones** should I ask for?" | choose what you **buy** |

> 💡 **Intuition.** Imagine you are learning to recognize mushrooms. An expert is available for one hour. You can (1) *look at thousands of photos without captions* and tell yourself "these two look alike, so they are probably the same species": that is **semi-supervised** learning; or (2) *choose carefully the ten mushrooms you will show the expert*, bringing the ones that make you hesitate the most: that is **active** learning. The two can be combined.

## The path of this chapter

- **8.1 Why, and under which assumptions**: what unlabeled data *can* bring, the four assumptions that make it possible, the cases where it **hurts**, and the only honest evaluation tool of this chapter, the **learning curve by label budget**.
- **8.2 Self-training and label propagation**: two concrete methods, one that labels the easy cases by itself, the other that lets the labels "flow" along a similarity graph.
- **8.3 Active learning**: the loop "train, choose, ask, start again", the selection criteria (uncertainty, margin, entropy, committee, density), the **sampling bias trap**, the **cold start** and a small cost calculation.

> 📒 **Practice.** The workbook for this chapter contains eight guided applications (learning curves, self-training, propagation, co-training, an active loop written by hand, committee, sampling bias, cost calculation) and twelve solved exercises. Each section of the book points to the ones that extend it.

## The data of the chapter

Two datasets will serve from start to finish, **with nothing to download**:

| Dataset | Nature | Size | Role |
|---|---|---|---|
| **Handwritten digits** (`load_digits` from scikit-learn) | **real**: 8 × 8 pixel images of handwritten digits, 10 classes | 1,797 images; we keep 1,347 of them as a **pool** to be labeled and 450 as a **test set** | well-grouped classes: the case where the methods of this chapter shine |
| **Customers of the shop** (`data/customers_ml.csv`, Volume III) | **simulated**: 12,000 customers, churn at 90 days (14%) | 9,000 in the pool, 3,000 in the test set | mixed features (numbers, categories) and overlapping classes: the case where these methods **disappoint** |

The labels of these two datasets are in fact all known: this is what lets us **simulate** a limited label budget (we "hide" almost all the labels, then measure what the methods can do) and check, at the end, whether they guessed right. The customers are harder: features of different natures and overlapping classes, as in real life.

> ⚠️ **A convention to know.** In scikit-learn, an observation **without a label** is marked by the value `-1` in the label vector. Semi-supervised methods receive the *whole* feature table $X$, and a vector $y$ in which only a few entries are filled in.

```python noexec
y_partial = np.full(len(y), -1)              # -1 = "no label"
y_partial[labeled_indices] = y[labeled_indices]
```

```python hide
import sys, warnings
sys.path.insert(0, "build")
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import tools_ch08 as o
import style
from style import BLUE, ORANGE, AQUA, VIOLET, RED, INK2, MUTED
from sklearn.linear_model import LogisticRegression
from sklearn.semi_supervised import LabelSpreading, SelfTrainingClassifier

style.setup()
Xp, Xt, yp, yt = o.load_digits_split()              # digits: pool and test
Xc, Xct, yc, yct = o.load_churn()                   # customers: pool and test
print("digits: pool", Xp.shape, "test", Xt.shape, "| customers: pool", Xc.shape, "test", Xct.shape,
      "| churn", round(yc.mean(), 3), round(yct.mean(), 3))
```
<!--output-->
```text
digits: pool (1347, 64) test (450, 64) | customers: pool (9000, 49) test (3000, 49) | churn 0.14 0.14
```
