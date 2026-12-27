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

```python hide-code
import os, sys, tempfile, shutil, importlib
import numpy as np
import pandas as pd

sys.path.insert(0, "build")
import shop_data4

mn = np.load("data/mnist_subset.npz")
sales = pd.read_csv("data/daily_sales.csv")
reviews = pd.read_csv("data/reviews.csv")
customers = pd.read_csv("data/customers_ml.csv")
sources = {name: pd.read_csv(f"data/sources/{name}.csv") for name in
           ["orders_export", "customers_crm", "product_catalog", "product_supplier", "truth_customers", "truth_products"]}
print(f"mnist (training)       {mn['x_train'].shape[0]:6d} images {mn['x_train'].shape[1]}x{mn['x_train'].shape[2]}")
print(f"mnist (test)           {mn['x_test'].shape[0]:6d} images")
for name, tab in [("daily_sales", sales), ("reviews", reviews), ("customers_ml", customers)]:
    print(f"{name:22s} {tab.shape[0]:6d} rows, {tab.shape[1]:2d} columns, {int(tab.isna().sum().sum()):5d} missing value(s)")
for name, tab in sources.items():
    print(f"sources/{name:22s} {tab.shape[0]:6d} rows, {tab.shape[1]:2d} columns")
```
<!--output-->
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

```python hide
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import style
style.setup()
x, y = mn["x_train"], mn["y_train"]
fig, axes = plt.subplots(2, 10, figsize=(10, 2.5))
for c in range(10):
    for r in range(2):
        axes[r, c].imshow(x[np.where(y == c)[0][r]], cmap="gray_r")
        axes[r, c].axis("off")
        axes[r, c].grid(False)
    axes[0, c].set_title(str(c), fontsize=10)
style.save(fig, "ch00-mnist.png")
print("images per digit (training):", np.bincount(y, minlength=10).tolist())
print("pixel values:", int(x.min()), "to", int(x.max()), "; share of nonzero pixels:", round(float((x > 0).mean()), 3), "; mean pixel:", round(float(x.mean()), 1))
print("test: images per digit", np.bincount(mn["y_test"], minlength=10).tolist())
```
<!--output-->
```text
figure: ch00-mnist.png
images per digit (training): [986, 1125, 999, 1020, 975, 902, 982, 1042, 975, 994]
pixel values: 0 to 255 ; share of nonzero pixels: 0.192 ; mean pixel: 33.4
test: images per digit [197, 225, 200, 204, 195, 180, 197, 208, 195, 199]
```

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

```python hide
print("period:", sales["date"].iloc[0], "to", sales["date"].iloc[-1], "(", len(sales), "days )")
print("sales: mean", round(sales["sales"].mean(), 1), "median", round(sales["sales"].median(), 1), "maximum", round(sales["sales"].max(), 1), "minimum", round(sales["sales"].min(), 1))
print("share of days on promotion:", round(sales["promo"].mean(), 3))
print("mean by day of the week (0 = Monday):", sales.groupby("weekday")["sales"].mean().round(1).tolist())
print("December:", round(sales.loc[sales["month"] == 12, "sales"].mean(), 1), "; other months:", round(sales.loc[sales["month"] != 12, "sales"].mean(), 1))
print("mean by year:", sales.groupby(sales["date"].str[:4])["sales"].mean().round(1).to_dict())
print("promo effect (mean with / without):", round(sales.loc[sales["promo"] == 1, "sales"].mean(), 1), "/", round(sales.loc[sales["promo"] == 0, "sales"].mean(), 1))
```
<!--output-->
```text
period: 2023-01-01 to 2025-12-31 ( 1096 days )
sales: mean 154.1 median 145.3 maximum 356.2 minimum 67.2
share of days on promotion: 0.07
mean by day of the week (0 = Monday): [115.8, 124.1, 132.9, 146.0, 175.1, 224.0, 161.0]
December: 182.6 ; other months: 151.4
mean by year: {'2023': 135.3, '2024': 153.4, '2025': 173.5}
promo effect (mean with / without): 187.4 / 151.5
```

Sales average \$154.10 a day (from \$67.20 to \$356.20). Saturday (day 5) is the strong day, with \$224.00 on average, against \$115.80 on Monday. The yearly mean goes from \$135.30 in 2023 to \$153.40 in 2024, then \$173.50 in 2025. December is about one fifth stronger than the other months (\$182.60 against \$151.40), and the 7% of days on promotion sell \$187.40 on average, against \$151.50. These are the structures that a recurrent network will have to learn.

## Customer reviews: `reviews.csv`

Chapter 2 works on **text**: eight thousand customer reviews, in English, each with a rating from 1 to 5, the main topic (delivery, quality, price, service, packaging), the category of the product (A to D) and the purchase channel. These reviews are **simulated**: the text was made by assembling ready-made sentences, with typos, a few emojis, some very short reviews ("Nothing", "Great !!"), some reviews in French, sentences with a **negation** ("Fast, the delivery? Not really.") and about 8% of disagreements between the tone of the text and the rating.

```python hide
a = reviews.copy()
vocab_fr = set(sum(shop_data4.FRENCH.values(), []))
negated = set(sum([v for d in shop_data4.NEGATED.values() for v in d.values()], []))
has_negation = lambda t: any(p.lower() in t.lower() for p in negated)      # an opening ("Frankly, ...") lowers the first letter
print("ratings:", a["rating"].value_counts().sort_index().to_dict())
print("French:", int(a["text"].isin(vocab_fr).sum()), round(100 * a["text"].isin(vocab_fr).mean(), 1))
print("very short (< 3 words):", int((a["text"].str.split().str.len() < 3).sum()))
print("with a negated sentence:", int(a["text"].apply(has_negation).sum()))
print("median length (words):", int(a["text"].str.split().str.len().median()), "; maximum:", int(a["text"].str.split().str.len().max()))
print("topics:", a["topic"].value_counts().to_dict())
print("channels:", a["channel"].value_counts().to_dict(), "; categories:", a["category"].value_counts().sort_index().to_dict())
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
b = a[a["rating"] != 3].copy()
b["positive"] = (b["rating"] >= 4).astype(int)
Xa, Xb, ya, yb = train_test_split(b["text"], b["positive"], test_size=0.25, random_state=0, stratify=b["positive"])
vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2)
lr = LogisticRegression(max_iter=3000, C=3).fit(vec.fit_transform(Xa), ya)
print("non-neutral reviews:", len(b), "; share positive:", round(b["positive"].mean(), 3))
print("TF-IDF + logistic regression baseline, test accuracy:", round(lr.score(vec.transform(Xb), yb), 3))
neg = Xb.apply(has_negation)
print("on the reviews with a negation:", int(neg.sum()), "reviews; accuracy", round(lr.score(vec.transform(Xb[neg]), yb[neg]), 3), "; without a negation:", round(lr.score(vec.transform(Xb[~neg]), yb[~neg]), 3))
fr = Xb.isin(vocab_fr)
print("on the reviews in French:", int(fr.sum()), "; accuracy", round(lr.score(vec.transform(Xb[fr]), yb[fr]), 3))
```
<!--output-->
```text
ratings: {1: 564, 2: 704, 3: 1234, 4: 2426, 5: 3072}
French: 433 5.4
very short (< 3 words): 303
with a negated sentence: 2994
median length (words): 11 ; maximum: 35
topics: {'delivery': 2234, 'quality': 2181, 'service': 1411, 'price': 1321, 'packaging': 853}
channels: {'Website': 3699, 'Social': 2310, 'Shop': 1991} ; categories: {'A': 2387, 'B': 2365, 'C': 1614, 'D': 1634}
non-neutral reviews: 6766 ; share positive: 0.813
TF-IDF + logistic regression baseline, test accuracy: 0.941
on the reviews with a negation: 755 reviews; accuracy 0.959 ; without a negation: 0.927
on the reviews in French: 94 ; accuracy 0.957
```

The ratings are mostly good (5,498 ratings of 4 or 5 out of 8,000); 433 reviews (5.4%) are in French, 303 have fewer than three words, and 2,994 contain a sentence with a negation. The median review has 11 words (35 at most).

> ⚠️ **This corpus is easier than a real one, and we must say so.** Because the text is assembled from a small number of ready-made sentences, very simple methods read it almost perfectly. A logistic regression on the frequencies of words and pairs of words (TF-IDF, section 2.1) tells positive reviews (rating of 4 or 5) from negative ones (rating of 1 or 2) with an accuracy of **0.941** on reviews set aside. This figure will be the **baseline** of chapter 2: a more sophisticated model has to beat it to justify its cost. Against intuition, the baseline does no worse on negated sentences (0.959 on 755 reviews) or on the reviews in French (0.957 on 94 reviews): these sentences too are repeated from one review to another, so they can be memorized. On real reviews, the gap would be much wider; chapter 2 will remind you of it.

## The customers: `customers_ml.csv`

For putting a model into production (chapter 4 and the workbook project), we take the 12,000 customers of Volume III **as they are**: the file is a copy of the one in that volume (same seed, same columns), so that this book can be read without it. It has 24 columns: an identifier, **19 input features** (purchasing behavior, satisfaction, support, age, city, channel…), three outcome columns and one booby-trapped column. The target to predict is `churn_90d` (1 if the customer places no order in the following 90 days), which is 1 for 14% of the customers.

```python hide
print("customers_ml:", customers.shape, "; 90-day churn:", round(customers["churn_90d"].mean(), 3))
print("columns:", customers.columns.tolist())
targets = ["customer_id", "churn_90d", "spend_6m", "true_segment", "orders_after_target"]
print("input features:", len([c for c in customers.columns if c not in targets]))
print("missing by column:", {k: int(v) for k, v in customers.isna().sum().items() if v > 0})
```
<!--output-->
```text
customers_ml: (12000, 24) ; 90-day churn: 0.14
columns: ['customer_id', 'age', 'city', 'acquisition_channel', 'device', 'tenure_months', 'orders_12m', 'average_order', 'spend_12m', 'recency_days', 'returns_12m', 'average_satisfaction', 'support_tickets_12m', 'loyalty_program', 'promos_received_12m', 'promo_share', 'email_open_rate', 'average_delivery_days', 'preferred_category', 'area_income', 'churn_90d', 'spend_6m', 'true_segment', 'orders_after_target']
input features: 19
missing by column: {'device': 1829, 'average_order': 1630, 'average_satisfaction': 1533, 'average_delivery_days': 1434}
```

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

```python hide
orders, crm = sources["orders_export"], sources["customers_crm"]
print("orders: rows", len(orders), "; distinct identifiers", orders["order_id"].nunique(), "; exact duplicate rows", int(orders.duplicated().sum()))
print("orders: missing quantities", int(orders["quantity"].isna().sum()), "; negative", int((orders["quantity"] < 0).sum()), "; unknown customers (999999)", int((orders["customer_id"] == 999999).sum()))
print("orders: prices with a comma", int(orders["unit_price"].astype(str).str.contains(",").sum()), "; dates in dd/mm/yyyy format", int(orders["date"].str.contains("/").sum()), "; mm-dd-yyyy format", int(orders["date"].str.match(r"^\d\d-\d\d-\d{4}$").sum()))
print("crm: rows", len(crm), "; distinct emails (ignoring case)", crm["email"].str.lower().nunique(), "; distinct spellings of cities", crm["city"].nunique(), "; distinct normalized cities", crm["city"].str.strip().str.capitalize().nunique())
print("truth_customers: distinct people", sources["truth_customers"]["true_id"].nunique())
print("catalog:", len(sources["product_catalog"]), "products; supplier:", len(sources["product_supplier"]), "; supplier rows without a match in the truth:", int((~sources["product_supplier"]["supplier_ref"].isin(sources["truth_products"]["supplier_ref"])).sum()))
print("supplier examples:", sources["product_supplier"]["description"].head(4).tolist())
print("catalog examples:", sources["product_catalog"]["label"].head(4).tolist())
```
<!--output-->
```text
orders: rows 19700 ; distinct identifiers 18000 ; exact duplicate rows 1524
orders: missing quantities 286 ; negative 226 ; unknown customers (999999) 359
orders: prices with a comma 5824 ; dates in dd/mm/yyyy format 5897 ; mm-dd-yyyy format 2017
crm: rows 5000 ; distinct emails (ignoring case) 4200 ; distinct spellings of cities 36 ; distinct normalized cities 12
truth_customers: distinct people 4200
catalog: 48 products; supplier: 40 ; supplier rows without a match in the truth: 0
supplier examples: ['Dish  cotton (lot)', 'Glass dish', 'Dish  ceramic (lot)', 'Ceramic bowl']
catalog examples: ['Dish in cotton', 'Dish in glass', 'Dish in ceramic', 'Bowl in ceramic']
```

In concrete terms: out of 19,700 order rows, there are only 18,000 distinct identifiers (1,700 rows too many), including 1,524 rows strictly identical to another; 286 quantities are missing and 226 are negative; 359 orders point to an unknown customer; 5,824 prices are written with a comma; 5,897 dates are in `dd/mm/yyyy` format and 2,017 in `mm-dd-yyyy` format. In the CRM, 5,000 rows actually describe 4,200 people; the cities are written there in 36 ways, which come down to 12 once case and spaces are normalized. And the supplier knows only 40 of the 48 products in the catalog, with labels that do not have the same form ("Ceramic bowl" for "Bowl in ceramic").

## A large volume of transactions: `large_volume`

Chapter 3 needs data that **do not fit comfortably** in a pandas session. Rather than storing hundreds of megabytes in the repository, the script supplies a function, `shop_data4.large_volume(n)`, which **writes on demand** `n` transactions (customer, product, store, channel, amount, date) in several files in **Parquet** format, with a fixed seed: the same figures on every run, and nothing bulky in the repository. For 5 million rows:

```python hide
import pyarrow.parquet as pq
d = tempfile.mkdtemp(prefix="gv_", dir=os.environ.get("TMPDIR"))
shop_data4.large_volume(5_000_000, files=8, folder=d)
files = sorted(os.listdir(d))
size = sum(os.path.getsize(os.path.join(d, f)) for f in files)
sch = pq.read_schema(os.path.join(d, files[0]))
print("files:", len(files), "; rows per file:", pq.read_metadata(os.path.join(d, files[0])).num_rows, "; total:", sum(pq.read_metadata(os.path.join(d, f)).num_rows for f in files))
print("total size on disk (MB):", round(size / 1e6))
print("schema:", [(n, str(t)) for n, t in zip(sch.names, sch.types)])
tab = pq.read_table(os.path.join(d, files[0])).to_pandas()
print("memory of one file loaded in pandas (MB):", round(tab.memory_usage(deep=True).sum() / 1e6))
shutil.rmtree(d)
```
<!--output-->
```text
files: 8 ; rows per file: 625000 ; total: 5000000
total size on disk (MB): 71
schema: [('transaction_id', 'int64'), ('date', 'timestamp[ms]'), ('customer_id', 'int64'), ('product_id', 'int32'), ('store', 'string'), ('channel', 'string'), ('amount', 'double')]
memory of one file loaded in pandas (MB): 40
```

The 5 million rows are spread over 8 files of 625,000 rows and take up 71 MB on disk (Parquet is a compressed columnar format); a single one of these files, loaded in pandas, already takes up 40 MB in memory. The figures of chapter 3 are modest on the scale of a real company: they are enough to show the mechanisms, not to reproduce the difficulties of a cluster.

## The pretrained models

Three examples in this volume use models **already trained** by others. They are downloaded **only once**, at a **pinned revision**, by the script `build/download_models.py`, into a `models/` folder that is not versioned; after that, the book runs **offline**.

| Model | Role | Parameters | Disk | License | Chapter |
|---|---|---|---|---|---|
| `paraphrase-multilingual-MiniLM-L12-v2` | sentence embeddings (vectors of dimension 384), many languages, including English and French | 117.7 M | 500 MB | Apache-2.0 | 2 |
| `SmolLM2-135M-Instruct` | small conversational language model (English) | 134.5 M | 272 MB | Apache-2.0 | 2 |
| ResNet-18 (ImageNet weights) | image recognition, for transfer learning | 11.7 M | 47 MB | BSD-3 code; weights trained on ImageNet (terms of use to be checked for commercial use) | 1 (optional) |

```python hide
import torch
torch.manual_seed(0)
torch.set_num_threads(2)
from sentence_transformers import SentenceTransformer
from transformers import AutoTokenizer, AutoModelForCausalLM
import torchvision

def cache_size(repo):
    folder = os.path.join(os.environ["HF_HOME"], "hub", "models--" + repo.replace("/", "--"), "snapshots")
    tot = 0
    for root, _, fs in os.walk(folder):
        for f in fs:
            tot += os.path.getsize(os.path.realpath(os.path.join(root, f)))
    return tot

print("offline variables:", {k: os.environ.get(k) is not None for k in ["HF_HOME", "TORCH_HOME", "HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE"]}, os.environ.get("HF_HUB_OFFLINE"), os.environ.get("TRANSFORMERS_OFFLINE"))
mini = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
st = SentenceTransformer(mini, device="cpu")
print("MiniLM: parameters (M)", round(sum(p.numel() for p in st.parameters()) / 1e6, 1), "; dimension", st.get_sentence_embedding_dimension(), "; disk (MB)", round(cache_size(mini) / 1e6))
smol = "HuggingFaceTB/SmolLM2-135M-Instruct"
tok = AutoTokenizer.from_pretrained(smol)
lm = AutoModelForCausalLM.from_pretrained(smol, dtype=torch.float32).eval()
print("SmolLM2: parameters (M)", round(sum(p.numel() for p in lm.parameters()) / 1e6, 1), "; vocabulary", len(tok), "; disk (MB)", round(cache_size(smol) / 1e6))
rn = torchvision.models.resnet18(weights=torchvision.models.ResNet18_Weights.IMAGENET1K_V1)
ckpt = os.path.join(os.environ["TORCH_HOME"], "hub", "checkpoints")
print("ResNet-18: parameters (M)", round(sum(p.numel() for p in rn.parameters()) / 1e6, 1), "; disk (MB)", round(sum(os.path.getsize(os.path.join(ckpt, f)) for f in os.listdir(ckpt)) / 1e6))
print("test sentence:", len(tok("The delivery was very fast.").input_ids), "tokens; in French:", len(tok("La livraison a été très rapide.").input_ids), "tokens")
```
<!--output-->
```text
offline variables: {'HF_HOME': True, 'TORCH_HOME': True, 'HF_HUB_OFFLINE': True, 'TRANSFORMERS_OFFLINE': True} 1 1
MiniLM: parameters (M) 117.7 ; dimension 384 ; disk (MB) 500
SmolLM2: parameters (M) 134.5 ; vocabulary 49152 ; disk (MB) 272
ResNet-18: parameters (M) 11.7 ; disk (MB) 47
test sentence: 6 tokens; in French: 13 tokens
```

> ⚠️ **Why such small models, and what this changes.** "State-of-the-art" language models have hundreds of billions of parameters and do not run on an ordinary computer. The only generative language model we can run here, SmolLM2, has 134.5 million, thousands of times fewer than the largest ones, and it was trained for **English**: its answers are approximate, and they get much worse in other languages. We use it to show **mechanisms** (splitting into tokens, step-by-step generation, the effect of the settings), never to judge what large models can do. A sentence like "The delivery was very fast." is split into 6 tokens with its vocabulary of 49,152 entries; its French translation, "La livraison a été très rapide.", takes 13.

Offline execution is enforced by four environment variables (`HF_HOME` and `TORCH_HOME` for the location of the models, `HF_HUB_OFFLINE=1` and `TRANSFORMERS_OFFLINE=1` to forbid any network access) that the volume's `Makefile` sets for you: if a model is missing, the program stops with a clear error instead of silently downloading it.

## The working environment

This volume uses the tools of the earlier volumes, plus a few heavy ones. Here are the installation commands (not run here: they install packages and programs on *your* machine). The **CPU** version of PyTorch is chosen on purpose: the default version on PyPI pulls in several gigabytes of libraries for graphics cards, which are useless here. The basic numerical packages are **pinned** to the versions that produced the outputs of the book.

```bash noexec
python -m venv .venv && source .venv/bin/activate
pip install numpy==2.5.3 pandas==3.0.6 scipy scikit-learn==1.9.1 matplotlib
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu --extra-index-url https://pypi.org/simple
pip install transformers sentence-transformers pyspark duckdb pyarrow fastapi uvicorn httpx mlflow streamlit
pip install onnx onnxruntime beautifulsoup4 requests rapidfuzz pytesseract
sudo apt-get install default-jre-headless tesseract-ocr tesseract-ocr-eng    # Java for Spark, OCR with English
python build/download_models.py     # once: about 820 MB; after that, everything runs offline
```

```python hide
import platform
from importlib.metadata import version
print("Python        :", platform.python_version())
for name in ["numpy", "pandas", "scikit-learn", "torch", "torchvision", "transformers", "sentence-transformers", "pyspark", "duckdb", "pyarrow",
             "fastapi", "mlflow", "streamlit", "onnxruntime", "beautifulsoup4", "rapidfuzz", "pytesseract"]:
    print(f"{name:22s}:", version(name))
```
<!--output-->
```text
Python        : 3.13.3
numpy                 : 2.5.3
pandas                : 3.0.6
scikit-learn          : 1.9.1
torch                 : 2.14.1+cpu
torchvision           : 0.29.1+cpu
transformers          : 5.18.0
sentence-transformers : 6.1.0
pyspark               : 4.2.0
duckdb                : 1.5.6
pyarrow               : 25.0.1
fastapi               : 0.142.2
mlflow                : 3.16.1
streamlit             : 1.65.0
onnxruntime           : 1.30.0
beautifulsoup4        : 4.15.0
rapidfuzz             : 3.14.6
pytesseract           : 0.3.13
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
