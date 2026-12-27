# How to use this workbook

> "You understand by reading, you remember by building."

This workbook is the **companion to the book** of Volume IV (*Advanced and Modern Topics*). The book explains the ideas; the workbook puts them to work. It contains, chapter by chapter, **guided applications**, **exercises** and their **solutions**, then the **volume project** (deploying a model with a pipeline and monitoring) and the self-assessment.

## How to work with this workbook

1. **Read the section of the book first.** Each section that is continued here ends with a line like this one:
   > 📒 **Practice.** Workbook, chapter 1: application 1.1, exercises 1.1 to 1.4.
2. **Try before you look at the solution.** The statements are gathered under *Exercises*, the solutions under *Solutions* in the same chapter: this way you can search without seeing the answer.
3. **Type the code yourself** rather than copying it: change it, break it, read the error messages. In this volume, you learn mostly by changing a setting (the learning rate, the number of partitions, a unit upstream) and watching what happens to the result.
4. **Do the applications in order**: each one tells the story of a small study, with a question, steps, code and a reading of the results.
5. **Measure before you conclude.** A network "that learns", a service "that answers" or processing that is "faster" are claims that can be checked: each application asks for a figure, not an impression.

## Numbering and levels

Each chapter of the workbook goes with the chapter of the book that has the same number.

| Item | Numbering | Example |
|---|---|---|
| Application | `Application N.k` | Application 2.1: first application of chapter 2 |
| Exercise | `Exercise N.k` | Exercise 2.3: third exercise of chapter 2 |
| Solution | `Solution N.k` | Solution 2.3: solution to exercise 2.3 |

The difficulty of the exercises is shown by stars:

| Level | Meaning |
|---|---|
| ⭐ | direct application of a formula or an idea seen in the section |
| ⭐⭐ | asks you to combine two ideas, or for a short piece of reasoning |
| ⭐⭐⭐ | asks for some thought, a proof or a small experiment |

An exercise names the section of the book it puts into practice, for example "(section 1.2)".

## Data, models and environment

The data are those of the book, in the `data/` folder; the pretrained models are in `models/`. The shop's datasets are **simulated** with fixed seeds (script `build/shop_data4.py`): your results will be identical to those of the book.

| File | Contents |
|---|---|
| `mnist_subset.npz` | **real dataset**: 12,000 images of handwritten digits (10,000 for training, 2,000 for testing) |
| `daily_sales.csv` | the shop's daily sales: `date`, `sales`, `promo`, `weekday`, `month` |
| `reviews.csv` | reviews in English: `review_id`, `category`, `channel`, `rating`, `topic`, `text` |
| `customers_ml.csv` | the 12,000 customers of Volume III, with the target `churn_90d` |
| `sources/*.csv` | deliberately dirty "raw" exports: orders, CRM, catalogs, and the `truth_*` files that give the right answer |
| `large_volume` (function in `shop_data4.py`) | millions of transactions written **on demand** in Parquet format, in a folder ignored by Git |

The columns of `customers_ml.csv` have the same status as in Volume III (identifier, 19 inputs, target, and three columns **not to be used as inputs**: `spend_6m`, `true_segment`, `orders_after_target`). The dictionary of the other datasets is in the section "The volume's data, models, and environment" of the book. Each chapter of the workbook **stands alone**: it starts by reloading its data and redoing its imports.

## Running the code

Work from the volume's folder (the one that contains `data/` and `models/`), because the paths are relative (`data/customers_ml.csv`). You can work in a Jupyter notebook, in an editor with the `python` command, or in an interactive terminal.

> ⚠️ **Paths.** If Python answers `FileNotFoundError`, it is almost always because you are not in the right folder: check with `import os; print(os.getcwd())`.

> ⚠️ **Computing time.** The applications are sized to run in a few tens of seconds on an ordinary computer, **without a graphics card**. So a network is small here, a corpus is limited, and a "large volume" is a few million rows. If one of them is too slow on your computer, reduce the number of epochs or the sample, without changing the reasoning. Starting Spark takes about fifteen seconds: it is not frozen.

> ⚠️ **Offline.** After the one-time installation described in the book, nothing more needs to be downloaded. If a program tries to reach the network, an environment variable is missing (see the second check below).

## Checking your installation

Before you start, these three short blocks check that the libraries are installed, that the pretrained models load without a network, that Java and Tesseract can be found, and that a small network with a fixed seed gives the expected result. Your version numbers may differ from ours (see the book, section "The working environment"), as long as everything runs.

**1. The libraries.**

```python
import sys
from importlib import import_module
from importlib.metadata import version
print("python", sys.version.split()[0])
for p in ["torch", "transformers", "pyspark", "duckdb", "fastapi", "mlflow", "streamlit"]:
    import_module(p)                              # fails if the library is missing
    print(f"{p:13s}", version(p))
```
<!--output-->
```text
python 3.13.3
torch         2.14.1+cpu
transformers  5.18.0
pyspark       4.2.0
duckdb        1.5.6
fastapi       0.142.2
mlflow        3.16.1
streamlit     1.65.0
```

**2. The models, Java and Tesseract.**

```python
import os, subprocess
os.environ.setdefault("HF_HOME", "models/hf")       # local cache of the models
os.environ.setdefault("HF_HUB_OFFLINE", "1")        # forbids any download
from sentence_transformers import SentenceTransformer
st = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", device="cpu")
v = st.encode(["The delivery was fast.", "Parcel received very quickly."], normalize_embeddings=True)
print("embedding:", v.shape, "; similarity", round(float(v[0] @ v[1]), 3))
print("java:", subprocess.run(["java", "-version"], capture_output=True, text=True).stderr.splitlines()[0])
import pytesseract
print("tesseract:", pytesseract.get_tesseract_version(), "; English:", "eng" in pytesseract.get_languages())
```
<!--output-->
```text
embedding: (2, 384) ; similarity 0.749
java: openjdk version "21.0.9" 2025-10-21
tesseract: 5.5.0 ; English: True
```

**3. A small network, reproducible.**

```python
import torch
torch.manual_seed(0)
x = torch.linspace(-1, 1, 64).unsqueeze(1)
y = 3 * x + 0.5                                     # the line to recover
net = torch.nn.Linear(1, 1)
opt = torch.optim.SGD(net.parameters(), lr=0.5)
for _ in range(200):
    opt.zero_grad()
    loss = torch.nn.functional.mse_loss(net(x), y)
    loss.backward()
    opt.step()
print("slope", round(net.weight.item(), 3), "intercept", round(net.bias.item(), 3), "loss", f"{loss.item():.1e}")
```
<!--output-->
```text
slope 3.0 intercept 0.5 loss 2.4e-14
```

You should read a version for each library, a positive similarity between the two sentences, a version of Java and of Tesseract with `English: True`, then a slope close to 3 and an intercept close to 0.5. If the second block fails while looking for a model on the internet, the `models/` folder is missing: run `bash setup-env.sh` (see the book).

## Contents of the workbook

| Chapter | Contents |
|---|---|
| 1. Deep learning | backpropagation by hand, a network to train, convolutions on handwritten digits, forecasting with a recurrent network; ➕ frameworks, transfer learning, deep learning for tabular data |
| 2. NLP and language models | from text to numbers, embeddings, attention, a language model in practice and its evaluation; ➕ text mining, sentiment, search with embeddings |
| 3. Big data and distributed computing | partitions, mini-MapReduce, Spark queries on a large volume; ➕ event streams |
| 4. MLOps | reproducible pipelines, serving a model, monitoring and drift; ➕ orchestration, experiment tracking, continuous integration, API |
| 5. Data engineering | ETL, quality checks, reconciling dirty exports; ➕ governance, collecting data through an API |
| 6 and 7 (optional) | cloud platforms (costs, risks); demo applications |
| Project and self-assessment | deploying a model with a pipeline and monitoring, then questions to check what you have learned |
