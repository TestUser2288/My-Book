## 3.4 ➕ Going further: AutoML and no-code ML tools

> 🧭 **Optional section.** Read it after section 3.3; it shows what these tools automate, how to write one in a few lines, and above all **how to read their leaderboard**.

**AutoML** ("automated" machine learning) and **no-code** ML tools promise to turn a table into a model in a few clicks: you point to the column to predict, the tool tries dozens of models and presents a ranking. They are useful, and an analyst will come across them. So you need to know **what they do**, **what they do not do**, and **how to read** what they announce.

```python hide
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch03 as O
import figs_ch03 as F
from sklearn.metrics import roc_auc_score
```

### 3.4.1 What these tools automate, and what they leave

The division of labor between the tool and the analyst looks like this.

| They automate | They leave to the analyst |
|---|---|
| basic treatment of the features (missing values, encoding of categories) | **the question** and the definition of the **target** (section 3.2.6) |
| trying many algorithms and settings | the **cutoff date** and the **split by time** (section 3.2.8) |
| cross-validation and the **ranking** of the trials | the hunt for **data leakage** (section 3.2.11), which few tools detect |
| sometimes ensembles of models, a deployment (API) | the **cost of errors** and the **effect of the action** (section 3.2.12) |
| a report (feature importance, curves) | the **explanation** to the person who decides, **consent**, monitoring |

The tool saves **tuning time**; it replaces neither the framing of the problem nor the rigor of the evaluation. A tool that is given a badly defined target or a leaking feature will produce, very fast and very well, an unusable model. **No commercial AutoML or no-code ML product is run in this book**; names, screens, and settings change from one version to the next, and you should turn to the documentation of the tool you choose. What follows is done with scikit-learn, to understand the principle.

### 3.4.2 A mini-AutoML in a few lines

The heart of an AutoML comes down to three ideas: **a search space** (models and settings), **a validation** that scores each trial, **a ranking**. Let us write it for case B, with the good practices of section 3.2: the validation must be **temporal**.

We have **eight quarterly cutoffs** (end of 2023 to September 2025). The first six are used to learn and to choose; the seventh (June 30, 2025) is **set aside** for the final test, to be opened only once. (We already looked at it in section 3.2 when we chose the ten features; since the sixty trials all start from those same features, this does no harm to the comparison between them.) To score a trial without touching the test, we replay the past: we learn on the first three cutoffs and validate on the fourth, then learn on the first four and validate on the fifth, and so on (three folds).

```python
S = O.panel(d)
CUTS = O.CUTOFFS[:6]              # six cutoffs to learn; the seventh (June 2025) stays sealed

def validate(cfg, folds=(3, 4, 5)):
    aucs = []
    for k in folds:               # learn on the first k cutoffs, validate on the next one
        tr, va = pd.concat([S[c] for c in CUTS[:k]]), S[CUTS[k]]
        m = O.build_model(cfg).fit(O.with_season(tr), tr["y"].values)
        aucs.append(roc_auc_score(va["y"], m.predict_proba(O.with_season(va))[:, 1]))
    return np.mean(aucs), np.std(aucs, ddof=1)

cfgs = O.configurations(60)       # 60 random configurations: logistic, tree, boosting, forest
res = pd.DataFrame([{**c, "cv": v[0], "cv_sd": v[1]} for c in cfgs for v in [validate(c)]])
```

Each trial is scored by the **average AUC over the three folds** and by the standard deviation across folds. Here is the top of the leaderboard.

```python
best5 = res.sort_values("cv", ascending=False).head(5)
print(best5[["id", "family", "cv", "cv_sd"]].round(4).to_string(index=False))
```
<!--output-->
```text
 id   family     cv  cv_sd
 43   forest 0.7346 0.0065
 34   forest 0.7344 0.0065
 60   forest 0.7344 0.0064
 12 boosting 0.7343 0.0059
 29   forest 0.7341 0.0063
```

We then open the sealed test **once**, for **all** the configurations (an AutoML tool rarely shows you this). This is what you need to look at to judge whether the ranking is reliable.

```python hide
trall, te_ = pd.concat([S[c] for c in CUTS]), S["2025-06-30"]
res["test"] = [roc_auc_score(te_["y"], O.build_model(c).fit(O.with_season(trall), trall["y"].values).predict_proba(O.with_season(te_))[:, 1]) for c in cfgs]
top = res.sort_values("cv", ascending=False)
t8 = top.head(8)
assert round(t8["cv"].max() - t8["cv"].min(), 4) == 0.0007 and round(t8["cv_sd"].mean(), 3) == 0.006
assert int((res["test"] > top.iloc[0]["test"]).sum()) + 1 == 16 and round(res[["cv", "test"]].corr(method="spearman").iloc[0, 1], 2) == 0.87
fb = res.groupby("family")["test"].max()
assert round(fb.max() - fb.min(), 3) == 0.005
lg_ = res[res["family"] == "logistic"].sort_values("cv", ascending=False).iloc[0]
assert round(top.iloc[0]["cv_sd"], 4) == 0.0065 and round(top.iloc[0]["cv"] - lg_["cv"], 3) == 0.003 and round(lg_["test"], 3) == 0.728
assert lg_["cv"] > top.iloc[0]["cv"] - top.iloc[0]["cv_sd"] / np.sqrt(3) and round(top.iloc[0]["cv_sd"] / np.sqrt(3), 3) == 0.004
```

```python
print(top.head(5)[["id", "family", "cv", "test"]].round(4).to_string(index=False))
print(res.groupby("family")[["cv", "test"]].max().round(4))
```
<!--output-->
```text
 id   family     cv   test
 43   forest 0.7346 0.7307
 34   forest 0.7344 0.7295
 60   forest 0.7344 0.7313
 12 boosting 0.7343 0.7322
 29   forest 0.7341 0.7301
              cv    test
family                  
boosting  0.7343  0.7322
forest    0.7346  0.7313
logistic  0.7313  0.7279
tree      0.7252  0.7269
```

### 3.4.3 The leaderboard trap

Two phenomena can be read in these outputs. They are the reason not to trust a tool's leaderboard blindly.

**1. The leaders are tied.** The validation scores of the eight best trials fit within 0.0007 of AUC, while the standard deviation **across folds** of a single trial is about 0.006: the gaps between them are nearly **ten times smaller** than the noise. Their order is not information: the winner of the validation comes **sixteenth out of sixty** on the test, and the best on the test was only fourth in the validation. The validation knows how to **separate the good from the bad** (the order of the sixty trials is similar from one evaluation to the other, with a rank correlation of 0.87), but not **the good from one another**. On the test, the best of each family (regression, tree, boosting, forest) are within 0.005 of AUC of each other. The **family** matters little, the **tuning** matters little: what mattered was the features (section 3.3.2).

**2. The more you try, the more the winner is flattered.** Even when nothing really differs, the best of a hundred trials is the one that had **the most luck** on the validation set, and its score there is therefore too good. To measure this effect, let us create 200 logistic regressions that differ only in their subset of features and their regularization, and follow, over 200 random draws of a validation set (for each of two sizes, 500 and 4,000 customers), the gap between the **winner's score on the validation set** and its score **on all the other customers**.

```python
P, y_te = O.logistic_variants(S)          # 200 variants, scores on the test cutoff
opt = O.optimism(P, y_te)                 # the winner's AUC on the validation set minus on the rest
gap = opt.pivot(index="candidates", columns="validation", values="gap").mul(100).round(2)
print(gap.rename(columns=lambda c: f"{c} customers"))
```
<!--output-->
```text
validation  500 customers  4000 customers
candidates                               
1                   -0.01           -0.08
5                    0.56            0.01
20                   0.66            0.01
60                   1.03            0.11
200                  1.17            0.21
```

```python hide
F.fig_leaderboard(res, opt)
```
<!--output-->
```text
figure: ch03-leaderboard.png
```

![Left, the top eight trials of the mini-AutoML: their validation scores are tied (the bar is the standard deviation across folds) and do not reproduce their order on the test. Right, the gap between the winner's score on the validation set and on the rest: it grows with the number of trials and shrinks with the size of the validation set.](figures/ch03-leaderboard.png)

With a validation set of **500 customers**, the winner among 200 trials is flattered by about **1.2 points of AUC**, more than twice the gap between the best of the model families (0.5 points); with 4,000 customers, it is only 0.2 points. This is the **winner's curse**: we select what was lucky, then mistake luck for talent. There are three ways to fight it.

- **Set a test aside, and open it only once**, as here (the seventh cutoff). Every time you consult it in order to choose, it becomes a second validation set.
- **Validate on a lot of data**, preferably over several periods (here, three temporal folds); validation on a small sample is fragile.
- **Choose the simplest model among those within one standard deviation of the best** (the "one-standard-deviation rule"). Here, logistic regression is 0.003 of AUC behind the best, whose standard deviation is 0.0065: we choose it. (The classic, stricter version divides this standard deviation by the square root of the number of folds, which gives 0.004; the regression passes that too.) It loses 0.003 of AUC on the test, but it can be explained, maintained, and monitored.

> ⚠️ **Pitfall.** A leaderboard that shows "best model: 0.7346" to four decimals gives an **illusion of precision**. Without the standard deviation across folds or an interval, you do not know whether the lead over the next one means anything. If the tool does not show them, compute them; if it does not let you compute them, be wary of its rankings.

### 3.4.4 Evaluating a no-code tool

A no-code tool is often the right choice: it avoids writing code that nobody will maintain, and it delivers reasonable models. Evaluate it with the same questions as those of the handover file, adapted to the tool.

1. **How does it split the data?** At random (a risk of optimism as soon as time matters) or by time? Can you **set** the cutoff date?
2. **Can you exclude features?** Does it flag suspicious ones (a feature that "predicts" almost perfectly is a likely leak)?
3. **Which metric does it optimize?** The one of the decision (gain in dollars, recall at 20%) or a generic metric?
4. **Are the probabilities calibrated?** If not, you cannot use them in a cost calculation.
5. **What does it show of the uncertainty?** Standard deviation across folds, an interval, or nothing.
6. **Can the result be reproduced** (seed, versions, export of the model)? A result that changes with every run cannot be documented.
7. **Where do the data go?** A hosted tool receives the company's data: confidentiality, people's consent, location of the data.
8. **How does it monitor the model once it is in service?**

> ✅ **Key takeaways from section 3.4.** An AutoML automates **the tuning**, not the framing of the problem nor the rigor of the evaluation. Its leaderboard is **noisy**: the best are often tied, and **the more you try, the more the winner is flattered**. Keep a **sealed test**, validate **over time** on a lot of data, and choose **the simplest among the best**.

> 📒 **Practice.** Workbook, chapter 3: application 3.8, exercises 3.11 and 3.12.
