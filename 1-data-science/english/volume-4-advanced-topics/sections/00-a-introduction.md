# Introduction: from models to systems

> "A model has value only from the day someone uses it, and it keeps that value only as long as someone takes care of it."

## Where Volume III left us

Volume III taught you to **build an honest predictive model**: frame the problem, split the data, avoid data leakage, compare with a baseline, choose a metric, calibrate, explain. Its final project, on a real dataset of credit defaults, led to a model with an AUC of 0.78 on customers it had never seen, with its confidence interval, a threshold chosen from the costs, a checked calibration and a fairness analysis (Volume III, workbook, volume project).

That is a real result, but it is not yet a **service**. The owner of the shop does not want a notebook: she wants the list of customers to contact, **every Monday morning**. It should arrive on its own, it should not go wrong silently when something changes upstream, it should cost a reasonable amount, and someone else should be able to explain it and take it over if the person who wrote it leaves. This volume is about everything that separates the model from this service.

> 💡 **Intuition.** A model is a **function**: numbers go in, a number comes out. A system is an **organization** around this function: where the inputs come from, who checks that they are sound, where the computation runs, who reads the output, how we notice that the function is no longer right, and how we replace it without interrupting the service. Volume III took care of the function; this one takes care of the organization.

The volume also widens the range of models. **Deep neural networks** and **language models** open up problems (recognizing an image, reading a review, answering a question) that a table of numbers cannot express; **distributed computing** makes it possible to process volumes of data that pandas cannot hold. These larger models make the organization around them even more necessary.

## A model in a notebook is not a product

### Five gaps

Between the notebook where the model was developed and the service that uses it, five gaps almost always appear.

| Gap | In the notebook | In production |
|---|---|---|
| **Data** | one clean, frozen file, already prepared | sources that change, arrive late, contain duplicates, different units, missing values (chapter 5) |
| **Scale** | everything fits in memory, we rerun whenever we like | millions of rows, deadlines to meet, computations spread over several machines (chapter 3) |
| **Reliability** | if it crashes, we rerun the cell | the service must answer, or fail **cleanly**; a wrong result without an error is worse than an error (chapter 4) |
| **Cost** | free: it is a laptop | computing, storage, licenses, people's time; a very large model does not always pay for itself (chapters 2 and 6) |
| **Maintenance** | the model is "finished" | the world changes: the model ages, and we have to monitor it, retrain it, know which version produced which prediction (chapter 4) |

### A failure that makes no noise

Here is a deliberately ordinary example. Take the customer churn model of Volume III again (a gradient boosting model, trained on 9,000 customers and evaluated on 3,000 others). It works well. Then, upstream, someone changes an extraction: the amount spent over twelve months is no longer expressed in **dollars** but in **cents**. The model therefore receives amounts a hundred times too large.

```python hide
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

d = pd.read_csv("data/customers_ml.csv")
excluded = ["customer_id", "spend_6m", "true_segment", "orders_after_target", "churn_90d"]
X, y = d.drop(columns=excluded), d["churn_90d"]
for c in ["city", "acquisition_channel", "device", "preferred_category"]:
    X[c] = X[c].astype("category")
Xa, Xt, ya, yt = train_test_split(X, y, train_size=9000, test_size=3000, random_state=0, stratify=y)
m = HistGradientBoostingClassifier(random_state=0, categorical_features="from_dtype").fit(Xa, ya)
p0 = m.predict_proba(Xt)[:, 1]
print("base   AUC %.3f  mean proba %.3f  actual rate %.3f  mean amount %.1f"
      % (roc_auc_score(yt, p0), p0.mean(), yt.mean(), Xt.spend_12m.mean()))

Xc = Xt.copy()
Xc[["spend_12m", "average_order"]] *= 100            # dollars -> cents, without any error
p1 = m.predict_proba(Xc)[:, 1]
print("cents  AUC %.3f  mean proba %.3f  mean amount %.1f  missing values added %d"
      % (roc_auc_score(yt, p1), p1.mean(), Xc.spend_12m.mean(),
         int(Xc.isna().sum().sum() - Xt.isna().sum().sum())))
ch = np.abs(p1 - p0)
print("change > 0.05: %d / %d (%.1f%%)  maximum %.3f" % ((ch > .05).sum(), len(ch), 100 * (ch > .05).mean(), ch.max()))

Xd = Xt.copy()
Xd["recency_days"] += 40
Xd["average_satisfaction"] -= 0.4
p2 = m.predict_proba(Xd)[:, 1]
print("drift  mean proba %.3f (base %.3f)  share > 0.3: %.3f -> %.3f"
      % (p2.mean(), p0.mean(), (p0 > .3).mean(), (p2 > .3).mean()))
```
<!--output-->
```text
base   AUC 0.900  mean proba 0.126  actual rate 0.140  mean amount 181.2
cents  AUC 0.879  mean proba 0.085  mean amount 18119.1  missing values added 0
change > 0.05: 606 / 3000 (20.2%)  maximum 0.771
drift  mean proba 0.168 (base 0.126)  share > 0.3: 0.139 -> 0.198
```

The churn model gets an AUC of **0.900** on the test set, with a mean predicted probability of 0.126 for an actual rate of 0.14. After the change of unit (the mean amount goes from \$181 to "\$18,119"), **the program raises no error and produces no missing value**: it goes on answering. But its mean predicted probability falls to 0.085, the AUC to 0.879, and the prediction for **606 customers out of 3,000 (20.2%)** moves by more than 0.05; for one customer, it changes by 0.77. A list of "customers to contact" built on these predictions would be **wrong without anything to signal it**.

A second scenario, slower and more realistic, is **drift**: the behavior of the customers changes (here, 40 more days of recency and 0.4 points less satisfaction). The model is not broken, but the world is no longer the one it was trained on: the mean predicted probability rises from 0.126 to 0.168, and the share of customers above the 0.3 threshold goes from 13.9% to 19.8%. Knowing **whether the world has changed or the model is getting it wrong** takes monitoring (chapter 4).

> ⚠️ **The worst failure is the one we do not see.** A crash is fixed the same day; a silent degradation can last for months. The tools in this volume (input checks, tests, monitoring, drift detection) serve first of all to turn silent failures into **noisy** ones.

## What the earlier volumes give you

This volume assumes that you have read Volumes I to III, or that you have the same background. Each time a result is used, we cite it ("Volume III, section 2.4") so that you can go back and reread it.

| What you need to know | Where to review it |
|---|---|
| Gradient descent (at the heart of neural networks) | Volume I, section 1.3 (especially 1.3.3) |
| pandas, to work with a table | Volume I, section 4.4 |
| SQL: queries, joins, aggregations | Volume I, section 5.2 |
| Git, command line, virtual environments | Volume I, sections 6.1 and 6.3 |
| Logistic regression | Volume II, section 2.2 |
| Forecasting a time series | Volume II, section 4.3 |
| Framing a problem, splitting the data, data leakage | Volume III, section 1.1 |
| Cross-validation | Volume III, section 1.2 |
| Gradient boosting | Volume III, section 2.4 |
| Imbalanced classes | Volume III, section 4.3 |
| Metrics, calibration, interpretability | Volume III, sections 5.1, 5.2 and 5.3 |

## The map of the volume

The volume has **five main chapters** and **two optional extra chapters**. Each chapter has its counterpart in the **Exercises and Applications Workbook**.

```text
  1. DEEP LEARNING            2. LANGUAGE
  networks, convolutions,     tokens, embeddings,
  recurrence                  transformers, large models
        └───────────┬───────────┘
                    ▼
  3. DISTRIBUTED         4. MLOPS               5. DATA ENGINEERING
  COMPUTING              put into service,      build reliable data
  when the data          monitor, replace       upstream of any model
  no longer fit
                    ▼
  ➕ 6. Cloud Platforms       ➕ 7. Demo Applications
  Workbook: volume project (deploy a model, with a pipeline and monitoring)
```

| Chapter | Central question | You will be able to… |
|---|---|---|
| **1. Deep learning** | How does a network learn, and why do convolution and recurrence help? | compute a backpropagation, train a small network, read an image or a sequence |
| **2. NLP and language models** | How do we turn text into numbers, and what does a large language model really do? | split a text into tokens, use embeddings, explain attention, judge a language model |
| **3. Big data and distributed computing** | What changes when the data no longer fit on one machine? | think in partitions, write a Spark query, spot the expensive operations |
| **4. MLOps** | How do we go from a model to a reliable, monitored service? | build a reproducible pipeline, expose a model, monitor it, detect a drift |
| **5. Data engineering** | How do we make reliable data out of sources that are not? | design an ETL, measure quality, reconcile sources |
| ➕ **6. Cloud platforms** | What does the cloud change, and what does it cost? | place the main families of services and their risks |
| ➕ **7. Demo applications** | How do we let someone who does not code try out a model? | build a prototype application |
| **Workbook: project** | Can we put it all together? | deploy a model with a pipeline and monitoring |

> 🧭 **The extra chapters.** Chapters 6 and 7, along with every section marked ➕, are **optional**: you can read the first five chapters without them. They are there for those who want to go further.

## Six ideas that come back throughout the volume

1. **A result must be reproducible.** Versioned data, fixed seeds, recorded library versions, code run from start to finish: without these, we cannot tell whether a change comes from the model, the data or chance (chapter 4).
2. **Code must be testable, and must run without a network.** A program that runs only on its author's machine, or that silently downloads something at the moment it runs, is fragile. All the examples in this book run **offline** after a one-time installation.
3. **Say honestly what the tools do.** A fashionable tool is not an answer: we say what it is for, what it costs, what it does not do, and when a simpler solution is enough.
4. **Start small.** A simple model, a single file, a single machine: as long as that is enough, it is what we need. We change scale when a measurement justifies it, not because we can.
5. **Monitoring is part of the model.** With an unmonitored model, we do not know when it stops working (chapter 4).
6. **A language model is to be evaluated, not admired.** It writes with confidence, mistakes included. Faced with it, the evaluation standards of Volume III (test set, simple baseline, uncertainty) apply **more**, not less (chapter 2).

## How to work with this volume

### A book, and its workbook

This volume is made of **two books that go together**:

- **the book** (the one you are reading) explains the ideas: intuition, an example worked by hand, a proof when it sheds light, pitfalls, a summary;
- **the Exercises and Applications Workbook** contains everything you practice on: solved exercises, guided applications, and the project that closes the volume, with its self-assessment.

The book points to the workbook with a line at the end of the relevant sections:

> 📒 **Practice.** Workbook, chapter 1: application 1.1, exercises 1.1 to 1.4.

Read the section in the book first; then, if you want the idea to stick, move on to the workbook. You can also read the book on its own: nothing that is essential to understanding has been moved out.

### The rhythm of a section

For each concept: an **intuition**, a **tiny example worked by hand**, the **proof** when it sheds light, the **pitfalls**, then a **summary**. The callouts have fixed symbols:

| Callout | Role |
|---|---|
| 💡 **Intuition** | the idea in everyday language |
| 📐 **Proof** | the rigorous reasoning (you can skip it on a first reading) |
| ⚠️ **Pitfall** | the classic mistake and how to avoid it |
| 🧪 **Experiment / remark** | a simulation or a comment |
| ✅ **Key takeaways** | the summary of the section |
| 🧭 **Guide** | a reading guide, or an optional section |
| 📒 **Practice** | the pointer to the exercises and applications in the workbook |

### The code in this book

This is not a programming book: code appears only when it helps you understand. There is a little more of it here than in Volume III because, when the goal is to **put a model into service**, a Spark query, an API route or a deployment command *are* the subject: we then show them in short, commented blocks, with their results. Formulas, proofs and algorithms are still explained in mathematics and in plain English. The figures, simulations and numerical checks are produced by code that is **hidden** in the sources, but run every time the book is built: **every number quoted is reproducible**. The full versions are in the workbook and in the repository.

### Everything runs offline

After a **one-time installation** (the block of commands in the next section, which also downloads a few small pretrained models), all the executed examples of the book and the workbook run **without network access**. This is not a detail: it is what keeps a result reproducible over time, when a website disappears or a model changes version.

### Simulated data, one real dataset, small models

The shop's data are **simulated**, as in the earlier volumes (fixed seeds, programmed truth): this lets us know what we should have found. Only one dataset is real: handwritten digits (MNIST). As for the pretrained models, we use only **small** ones, able to run on an ordinary computer: this limits what we can make them say, and we say so every time.

> ⚠️ **Simulated does not mean easy.** A simulated dataset is *cleaner* than reality. The customer reviews of chapter 2, for example, are assembled from ready-made sentences: a very simple method reads them almost perfectly, which would not be true of real reviews.

### What could not be run

Some of the tools in this volume (Docker, Kubernetes, Airflow, Prefect, dbt, Kafka, Hadoop, TensorFlow, the cloud platforms) cannot run in the environment used to write the book. We do not pass over them in silence, because you will meet them: their code is shown in blocks explicitly marked **not executed**, and, whenever possible, we add a **minimal equivalent that does run** (for example a small orchestrator written in pure Python, or a mini-MapReduce) and that shows the same idea. What has not been checked here is described as such.
