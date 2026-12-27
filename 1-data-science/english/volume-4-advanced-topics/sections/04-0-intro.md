# Chapter 4: MLOps

> "A model that lives only in a notebook has not helped anyone yet."

The three previous volumes taught you to **build** good models: estimate them, validate them, explain them. This chapter answers the next question, the one people usually discover the hard way: **what happens the day after the model is good?** It has to be made usable by others (an application, a retention team, a sales team), kept reproducible, replaced without breaking whatever uses it, and we have to notice when it stops telling the truth. These practices as a whole have a name, **MLOps** (*machine learning operations*), by analogy with DevOps in software.

```python hide
import atexit, json, logging, math, os, shutil, sys, tempfile, time, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np, pandas as pd, joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import style
from style import BLUE, ORANGE, AQUA, VIOLET, RED, INK, INK2, MUTED
from sklearn.metrics import roc_auc_score
from tools_ch04 import *
style.setup()

WORK = tempfile.mkdtemp(prefix="ch04_", dir=os.environ.get("TMPDIR"))        # everything temporary lives here and disappears at the end
atexit.register(shutil.rmtree, WORK, ignore_errors=True)


def NUM(key, value):
    """Prints a number quoted in the prose: the text is checked against this output."""
    print("NUM", key, value)


def box(ax, x, y, w, h, text, color=BLUE, size=9.5, filled=False):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=color if filled else "#fcfcfb", ec=color, lw=1.5, zorder=2))
    ax.text(x, y, text, ha="center", va="center", fontsize=size, color="white" if filled else INK, zorder=3, linespacing=1.25)


def arrow(ax, p, q, color=INK2, rad=0.0, ls="-", lw=1.4):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=13, color=color, lw=lw, ls=ls,
                                 connectionstyle=f"arc3,rad={rad}", zorder=1, shrinkA=0, shrinkB=0))


d = load_data()
v1, v2 = model_v1(d), model_v2(d)
Xtr, Xte, Xpool, ytr, yte = d["Xtr"], d["Xte"], d["Xpool"], d["ytr"], d["yte"].to_numpy()
COLUMNS = list(d["X"].columns)
auc1, auc2 = roc_auc_score(yte, v1.predict_proba(Xte)[:, 1]), roc_auc_score(yte, v2.predict_proba(Xte)[:, 1])
NUM("n_customers", len(d["X"])); NUM("n_train", len(Xtr)); NUM("n_test", len(Xte)); NUM("n_pool", len(Xpool))
NUM("churn_rate", round(100 * d["y"].mean(), 1)); NUM("n_features", len(COLUMNS)); NUM("auc_v1", round(auc1, 3)); NUM("auc_v2", round(auc2, 3))

fig, ax = plt.subplots(figsize=(10.4, 4.5)); ax.set_xlim(0, 10.4); ax.set_ylim(0, 4.5); ax.axis("off")
stages = [(1.2, "Data\n(customers,\norders)", MUTED), (3.3, "Training\npipeline", BLUE), (5.4, "Model\n(versioned\nartifact)", BLUE), (7.5, "Service\n(API or batch)", AQUA), (9.4, "Decisions\n(retention\noffers)", ORANGE)]
for x, t, c in stages:
    box(ax, x, 3.35, 1.55, 1.15, t, c)
for (x1, _, _), (x2, _, _) in zip(stages[:-1], stages[1:]):
    arrow(ax, (x1 + 0.8, 3.35), (x2 - 0.8, 3.35))
box(ax, 5.2, 1.35, 8.8, 0.8, "Monitoring: system · data · scores · performance · costs", VIOLET, size=9.5, filled=True)
for x in (1.2, 7.5, 9.4):
    arrow(ax, (x, 2.75), (x, 1.76), VIOLET, ls="--")
arrow(ax, (2.9, 1.76), (3.3, 2.75), RED, ls=":")
ax.text(3.6, 2.2, "labels (90 days later)\n→ retraining", ha="left", va="center", fontsize=8.5, color=RED)
ax.text(5.2, 4.25, "The model is only one box out of five", ha="center", fontsize=10.5, color=INK)
style.save(fig, "ch04-mlops-chain.png")
```
<!--output-->
```text
NUM n_customers 12000
NUM n_train 7200
NUM n_test 2400
NUM n_pool 2400
NUM churn_rate 14.0
NUM n_features 19
NUM auc_v1 0.867
NUM auc_v2 0.893
figure: ch04-mlops-chain.png
```

## The path through this chapter

- **4.1 Pipelines and automation**: from the notebook to a reproducible project, the pipeline that is fitted once, tests of data and models, the pitfall of the skew between training and serving.
- **4.2 Deployment and serving**: the four ways to serve a model, serialization (and its dangers), a scoring API, and how to replace a model without breaking the service.
- **4.3 Monitoring**: what to watch, logging, living with labels that arrive late, tuning alerts that do not wear people out.
- ➕ **4.4 Orchestration**: task graphs, retries, idempotence, with a mini-orchestrator you can run.
- ➕ **4.5 Experiment tracking**: MLflow, the model registry, versioning data.
- ➕ **4.6 CI/CD, Docker, Kubernetes, REST APIs**: automating delivery, packaging, exposing a service cleanly.
- ➕ **4.7 Model monitoring and drift detection**: PSI, the Kolmogorov-Smirnov test, and a simulated month in production.

## The common thread: the churn model, from notebook to service

We go back to the **churn model** of Volume III (section 2.4): predict, for each of the shop's 12,000 customers, whether they will have stopped ordering within 90 days (`churn_90d`, 14.0% of churners). The columns that are targets or leaks (`spend_6m`, `true_segment`, and above all `orders_after_target`, the data leakage of Volume III, section 1.1) are excluded from the start: 19 input features remain. The data are **simulated** (fixed seeds); the models are the ones you know:

- **version 1**, a logistic regression with imputation, scaling and one-hot encoding, with an AUC of 0.867 on the test set;
- **version 2**, a histogram gradient boosting model that handles missing values and categories natively, with an AUC of 0.893.

For the needs of the chapter, the 12,000 customers are split into three sets that do not overlap: **7,200 for training**, **2,400 for testing** (used to judge once), and **2,400 in a "production pool"**, which will be our source of "new" customers in the sections on deployment and monitoring.

> 💡 **Intuition.** A model is a **function**; an ML system is a **production line**. The function is judged on a test set. The line is judged on its **reliability** (it runs every day), its **reproducibility** (we can build the same model again), its **traceability** (we know which version produced which decision) and its **vigilance** (it notices when the world changes). The next figure shows the five links of the chain; the chapter goes through them in order, then adds the tools that automate them.

![The links of an ML system: data, training pipeline, versioned model, service, decisions. Monitoring observes the whole; the labels that arrive later (here after 90 days) let us measure the real performance and retrain.](figures/ch04-mlops-chain.png)

## What is executed, and what is not

This book only shows examples that teach something. Everything that runs here runs **offline and inside the Python process**: the API is queried by a test client (no network port is opened), experiment tracking uses a temporary SQLite database, the orchestrator is a small Python program. On the other hand, **Airflow, Prefect, dbt, Docker, Kubernetes, CI/CD workflows, DVC and Flask** are not among the tools this book executes (they are not installed on the machine that produced it, or are not among its dependencies): their examples are given **not executed**, and marked as such, each time with a minimal equivalent you can run when there is one. The names of commercial tools are examples, not recommendations; their interfaces change fast (**check their documentation** before relying on them).
