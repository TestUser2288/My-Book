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


# The volume's data, models, and environment

## The volume's datasets

In this volume, the shop changes scale. Volume III observed twelve thousand customers; here we need **images** to recognize, **reviews** to read, **millions of rows** to process, **dirty exports** to clean, and a model to **put into service**. The datasets are therefore very different in kind: only one is **real** (handwritten digits), the others are **simulated** with fixed seeds (script `build/shop_data4.py`), so you will get exactly the same figures as in the book.

| File or source | Contents | Used mainly in |
|---|---|---|
| `mnist_subset.npz` | **real dataset**: 12,000 images of handwritten digits (28 × 28 pixels) | chapter 1 (networks, convolutions) |
| `daily_sales.csv` | the shop's daily sales over three years | chapter 1 (recurrent networks) |
| `reviews.csv` | customer reviews in English, with a rating from 1 to 5 | chapter 2 (language) |
| `customers_ml.csv` | the 12,000 customers of Volume III, with their 90-day churn | chapter 4 and the project (putting into production) |
| `sources/*.csv` | deliberately dirty "raw" exports (orders, customers, products) | chapter 5 (data engineering) |
| `large_volume` generator | millions of transactions, written on demand in Parquet format | chapter 3 (distributed computing) |

Let us load them and look, as always, at their shape and their missing values:

```text
mnist (training)        10000 images 28x28
mnist (test)             2000 images
daily_sales              1096 rows,  5 columns,     0 missing value(s)
reviews                  8000 rows,  6 columns,     0 missing value(s)
customers_ml            12000 rows, 24 columns,  6426 missing value(s)
sources/orders_export           19700 rows,  6 columns
sources/customers_crm            5000 rows,  6 columns
sources/product_catalog            48 rows,  4 columns
sources/product_supplier           40 rows,  3 columns
sources/truth_customers          5000 rows,  2 columns
sources/truth_products             40 rows,  2 columns
```

The 6,426 missing values of `customers_ml.csv` are **intentional** (we come back to them below); all the other datasets are complete, except for the raw exports, whose gaps are part of the exercise.

## Handwritten digits: `mnist_subset.npz`

Chapter 1 needs **images**: convolutional networks were invented for them. We use **MNIST**, a real classic: digits from 0 to 9 written by hand, scanned as 28 × 28 pixels in shades of gray (each pixel is an integer from 0, the background, to 255, the ink). It was put together by Yann LeCun, Corinna Cortes and Christopher Burges; we get it through OpenML, which lists it under the "Public" license (to be checked before any commercial use). To keep the training runs within the time of a book example, we keep only a **subset** drawn at random, stratified, with a fixed seed: 10,000 images for training and 2,000 for the test. The file, about 2 MB, is supplied; the script `build/download_mnist.py` shows how it was made.


![Two examples of each MNIST digit, taken from the training set. Each image is 28 × 28 pixels; handwriting varies a lot from one person to the next.](figures/ch00-mnist.png)

The ten classes are roughly balanced: from 902 images for the 5 to 1,125 for the 1 in the training set (from 180 to 225 in the test set). Only **19.2% of the pixels are nonzero**: an image is mostly background, with a mean pixel of 33.4 out of 255. This regularity will be useful in chapter 1.

## Daily sales: `daily_sales.csv`

To talk about **sequences**, chapter 1 goes back to the shop's sales, this time **day by day**, from January 1, 2023 to December 31, 2025 (1,096 days: 2024 is a leap year). The series mixes the effects we expect to find: steady growth, a **weekly** rhythm, a boost at the end of the year, occasional **promotions** and some noise.

| Column | Meaning |
|---|---|
| `date` | day, in `YYYY-MM-DD` format |
| `sales` | revenue of the day, in \$ |
| `promo` | 1 if there was a promotion that day |
| `weekday` | 0 for Monday, 6 for Sunday |
| `month` | number of the month |


Sales average \$154.10 a day (from \$67.20 to \$356.20). Saturday (day 5) is the strong day, with \$224.00 on average, against \$115.80 on Monday. The yearly mean goes from \$135.30 in 2023 to \$153.40 in 2024, then \$173.50 in 2025. December is about one fifth stronger than the other months (\$182.60 against \$151.40), and the 7% of days on promotion sell \$187.40 on average, against \$151.50. These are the structures that a recurrent network will have to learn.

## Customer reviews: `reviews.csv`

Chapter 2 works on **text**: eight thousand customer reviews, in English, each with a rating from 1 to 5, the main topic (delivery, quality, price, service, packaging), the category of the product (A to D) and the purchase channel. These reviews are **simulated**: the text was made by assembling ready-made sentences, with typos, a few emojis, some very short reviews ("Nothing", "Great !!"), some reviews in French, sentences with a **negation** ("Fast, the delivery? Not really.") and about 8% of disagreements between the tone of the text and the rating.


The ratings are mostly good (5,498 ratings of 4 or 5 out of 8,000); 433 reviews (5.4%) are in French, 303 have fewer than three words, and 2,994 contain a sentence with a negation. The median review has 11 words (35 at most).

> ⚠️ **This corpus is easier than a real one, and we must say so.** Because the text is assembled from a small number of ready-made sentences, very simple methods read it almost perfectly. A logistic regression on the frequencies of words and pairs of words (TF-IDF, section 2.1) tells positive reviews (rating of 4 or 5) from negative ones (rating of 1 or 2) with an accuracy of **0.941** on reviews set aside. This figure will be the **baseline** of chapter 2: a more sophisticated model has to beat it to justify its cost. Against intuition, the baseline does no worse on negated sentences (0.959 on 755 reviews) or on the reviews in French (0.957 on 94 reviews): these sentences too are repeated from one review to another, so they can be memorized. On real reviews, the gap would be much wider; chapter 2 will remind you of it.

## The customers: `customers_ml.csv`

For putting a model into production (chapter 4 and the workbook project), we take the 12,000 customers of Volume III **as they are**: the file is a copy of the one in that volume (same seed, same columns), so that this book can be read without it. It has 24 columns: an identifier, **19 input features** (purchasing behavior, satisfaction, support, age, city, channel…), three outcome columns and one booby-trapped column. The target to predict is `churn_90d` (1 if the customer places no order in the following 90 days), which is 1 for 14% of the customers.


> ⚠️ **Columns to keep out of the input features.** Besides the target, four columns are **not** input features: `customer_id` (an identifier), `spend_6m` (another target), `true_segment` (the latent class used to make the data: it does not exist in real life) and `orders_after_target` (the number of orders **after** the prediction date: this is the data leakage studied in Volume III, section 1.1, which would make a model impossible to use in production, since this information does not exist yet when we predict). The four columns with gaps (`device`, `average_order`, `average_satisfaction`, `average_delivery_days`) have from 1,434 to 1,829 missing values: a production service must know how to handle them.

## The dirty exports: `sources/`

Chapter 5 teaches you to **make a clean dataset out of sources that are not clean**. We therefore supply, in `data/sources/`, "raw" exports (the orders, the customer file of a CRM, and the products as seen by the in-house catalog and by a supplier) and two **truth** files that let us evaluate a reconciliation. The defects are **programmed**, so that we can check that we found them all:

| File | Rows | Programmed defects |
|---|---|---|
| `orders_export.csv` | 19,700 | duplicates, three date formats, prices with a decimal comma, missing or negative quantities, unknown customers |
| `customers_crm.csv` | 5,000 | the same person entered several times (email in capitals, misspelled city) |
| `product_catalog.csv` | 48 | reference products, with their in-house identifier |
| `product_supplier.csv` | 40 | the same products, with another reference and another label |
| `truth_customers.csv`, `truth_products.csv` | 5,000; 40 | the exact matches, **to be consulted only for evaluation** |


In concrete terms: out of 19,700 order rows, there are only 18,000 distinct identifiers (1,700 rows too many), including 1,524 rows strictly identical to another; 286 quantities are missing and 226 are negative; 359 orders point to an unknown customer; 5,824 prices are written with a comma; 5,897 dates are in `dd/mm/yyyy` format and 2,017 in `mm-dd-yyyy` format. In the CRM, 5,000 rows actually describe 4,200 people; the cities are written there in 36 ways, which come down to 12 once case and spaces are normalized. And the supplier knows only 40 of the 48 products in the catalog, with labels that do not have the same form ("Ceramic bowl" for "Bowl in ceramic").

## A large volume of transactions: `large_volume`

Chapter 3 needs data that **do not fit comfortably** in a pandas session. Rather than storing hundreds of megabytes in the repository, the script supplies a function, `shop_data4.large_volume(n)`, which **writes on demand** `n` transactions (customer, product, store, channel, amount, date) in several files in **Parquet** format, with a fixed seed: the same figures on every run, and nothing bulky in the repository. For 5 million rows:


The 5 million rows are spread over 8 files of 625,000 rows and take up 71 MB on disk (Parquet is a compressed columnar format); a single one of these files, loaded in pandas, already takes up 40 MB in memory. The figures of chapter 3 are modest on the scale of a real company: they are enough to show the mechanisms, not to reproduce the difficulties of a cluster.

## The pretrained models

Three examples in this volume use models **already trained** by others. They are downloaded **only once**, at a **pinned revision**, by the script `build/download_models.py`, into a `models/` folder that is not versioned; after that, the book runs **offline**.

| Model | Role | Parameters | Disk | License | Chapter |
|---|---|---|---|---|---|
| `paraphrase-multilingual-MiniLM-L12-v2` | sentence embeddings (vectors of dimension 384), many languages, including English and French | 117.7 M | 500 MB | Apache-2.0 | 2 |
| `SmolLM2-135M-Instruct` | small conversational language model (English) | 134.5 M | 272 MB | Apache-2.0 | 2 |
| ResNet-18 (ImageNet weights) | image recognition, for transfer learning | 11.7 M | 47 MB | BSD-3 code; weights trained on ImageNet (terms of use to be checked for commercial use) | 1 (optional) |


> ⚠️ **Why such small models, and what this changes.** "State-of-the-art" language models have hundreds of billions of parameters and do not run on an ordinary computer. The only generative language model we can run here, SmolLM2, has 134.5 million, thousands of times fewer than the largest ones, and it was trained for **English**: its answers are approximate, and they get much worse in other languages. We use it to show **mechanisms** (splitting into tokens, step-by-step generation, the effect of the settings), never to judge what large models can do. A sentence like "The delivery was very fast." is split into 6 tokens with its vocabulary of 49,152 entries; its French translation, "La livraison a été très rapide.", takes 13.

Offline execution is enforced by four environment variables (`HF_HOME` and `TORCH_HOME` for the location of the models, `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1` to forbid any network access) that the volume's `Makefile` sets for you: if a model is missing, the program stops with a clear error instead of silently downloading it.

## The working environment

This volume uses the tools of the earlier volumes, plus a few heavy ones. Here are the installation commands (not run here: they install packages and programs on *your* machine). The **CPU** version of PyTorch is chosen on purpose: the default version on PyPI pulls in several gigabytes of libraries for graphics cards, which are useless here. The basic numerical packages are **pinned** to the versions that produced the outputs of the book.

```bash
python -m venv .venv && source .venv/bin/activate
pip install numpy==2.5.3 pandas==3.0.6 scipy scikit-learn==1.9.1 matplotlib
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu --extra-index-url https://pypi.org/simple
pip install transformers sentence-transformers pyspark duckdb pyarrow fastapi uvicorn httpx mlflow streamlit
pip install onnx onnxruntime beautifulsoup4 requests rapidfuzz pytesseract
sudo apt-get install default-jre-headless tesseract-ocr tesseract-ocr-eng    # Java for Spark, OCR with English
python build/download_models.py     # once: about 820 MB; after that, everything runs offline
```


| Library | Version used | What it does | Chapters |
|---|---|---|---|
| `torch`, `torchvision` | 2.14.1 (CPU), 0.29.1 | neural networks, automatic differentiation | 1, 2 |
| `transformers` | 5.18.0 | language models, tokenization | 2 |
| `sentence-transformers` | 6.1.0 | sentence embeddings | 2 |
| `pyspark` (+ Java) | 4.2.0 | distributed computing, in local mode | 3 |
| `duckdb`, `pyarrow` | 1.5.6, 25.0.1 | SQL queries on files, Parquet format | 3, 5 |
| `fastapi` | 0.142.2 | serving a model through an API | 4 |
| `mlflow` | 3.16.1 | experiment tracking | 4 (optional) |
| `onnxruntime` | 1.30.0 | running an exported model | 4 |
| `rapidfuzz`, `beautifulsoup4` (and `requests`) | 3.14.6, 4.15.0 | reconciliation, data collection | 5 |
| `streamlit` | 1.65.0 | demo applications | 7 (optional) |
| `pytesseract` (+ Tesseract) | 0.3.13 | optical character recognition (OCR) | 1 (optional) |
| `scikit-learn`, `pandas`, `numpy` | 1.9.1, 3.0.6, 2.5.3 | the foundations from the earlier volumes | all |

Python 3.13 produced the outputs of this book.

> 🧭 **What does not run here.** Some of the volume's tools cannot run in the environment used to write the book: **Docker** and **Kubernetes** (no containers), **Airflow**, **Prefect** and **dbt** (heavy servers and orchestrators), **DVC**, **Kafka** and **Hadoop** (services to install), **TensorFlow/Keras**, and the **cloud platforms** (AWS, Azure, GCP: no account). Their code is shown in blocks marked *not executed*; whenever possible, we add a **minimal equivalent that does run** (a mini-orchestrator in Python, a mini-MapReduce, a local HTTP server) and that shows the same idea.

> ⚠️ **The results of a neural network vary slightly.** Training a network relies on random initializations and on parallel computations whose order can change from one library version to another. We always fix the seeds, but your last decimal may differ from the book's; a conclusion that changed with a version would not be a conclusion. We never quote durations in seconds: they depend on the machine.

> 🧭 **Ready?** In chapter 1, we start with neural networks: a simple idea (compose functions and correct their errors with the chain rule), which becomes powerful because it can be repeated millions of times.
