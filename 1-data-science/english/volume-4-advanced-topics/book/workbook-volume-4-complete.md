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


---

# Chapter 1: Deep Learning — exercises and applications

> 🧭 This workbook chapter goes with chapter 1 of the book (neural, convolutional and recurrent networks, frameworks, transfer and OCR, tabular data). The **applications** go through, with their code, experiments of which the book shows only the results; the **exercises** are done by hand or with a few lines; the **solutions** to the exercises are at the end.

## Setup

All the applications use the MNIST subset and the files of the `data/` folder, along with a few utility functions supplied with the book (`build/tools_ch01.py`): `set_seed`, `load_mnist`, `n_parameters`, `accuracy` and `train_model` (the training loop of section 1.4.3 of the book, with optional early stopping).

```python
import sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, torch, torch.nn as nn
sys.path.insert(0, "build")
from tools_ch01 import set_seed, load_mnist, n_parameters, accuracy, train_model

set_seed(0)
xi, yi, xte, yte = load_mnist()                    # images (N, 1, 28, 28), values in [0, 1]
xt, yt, xv, yv = xi[:4000], yi[:4000], xi[8000:9000], yi[8000:9000]
xt_p, xv_p, xte_p = xt.flatten(1), xv.flatten(1), xte.flatten(1)   # flattened versions (N, 784) for the dense networks
print(xt.shape, xv.shape, xte.shape)
```
<!--output-->
```text
torch.Size([4000, 1, 28, 28]) torch.Size([1000, 1, 28, 28]) torch.Size([2000, 1, 28, 28])
```


## Applications

### Application 1.1 — Backpropagation on a new network (section 1.1.5)

**Problem.** Write in `numpy` a function that computes, for a network with "two inputs, $n$ hidden neurons (tanh), one output (sigmoid)" and binary cross-entropy, the loss **and all the gradients**. Check it by **finite differences** on every parameter, then take one step of gradient descent and observe that the loss decreases. Input $\mathbf x=(0.5,\,-1)$, label $y=0$, three hidden neurons, weights drawn at random with seed 0.

```python
def forward_backward(theta, x, y):
    W1, b1, W2, b2 = theta[:6].reshape(3, 2), theta[6:9], theta[9:12], theta[12]
    a1 = np.tanh(W1 @ x + b1)                          # hidden layer
    p = 1 / (1 + np.exp(-(W2 @ a1 + b2)))              # output: probability of class 1
    loss = -(y * np.log(p) + (1 - y) * np.log(1 - p))
    d2 = p - y                                         # gradient at the output: prediction minus truth
    d1 = (W2 * d2) * (1 - a1 ** 2)                     # back to the hidden layer (derivative of tanh)
    return loss, np.concatenate([np.outer(d1, x).ravel(), d1, d2 * a1, [d2]])   # gradient of all the parameters

theta = np.random.default_rng(0).normal(0, 0.5, 13)    # 6 hidden weights, 3 biases, 3 output weights, 1 bias
x, y = np.array([0.5, -1.0]), 0.0
loss, grad = forward_backward(theta, x, y)

gap = 0.0                                              # finite differences, one parameter at a time
for k in range(13):
    h = np.zeros(13); h[k] = 1e-6
    numerical = (forward_backward(theta + h, x, y)[0] - forward_backward(theta - h, x, y)[0]) / 2e-6
    gap = max(gap, abs(numerical - grad[k]))
print("loss:", round(loss, 4), "| largest gap with the finite differences:", f"{gap:.1e}")
```
<!--output-->
```text
loss: 0.1618 | largest gap with the finite differences: 4.1e-11
```


**Solution.** The gradients of the function agree with the finite differences to within $4.1\times10^{-11}$: the backpropagation is correct. The point to remember is the **structure**: the error signal `d2 = p - y` travels back to the hidden layer, multiplied by the output weights and by the derivative of the activation ($1-a^2$ for tanh). One step of gradient descent (learning rate 0.5) takes the loss from 0.1618 to 0.1363.

### Application 1.2 — Optimizers and learning rate (section 1.1.7)

**Problem.** Train the same 784-64-10 network for 6 epochs with plain SGD, SGD with momentum and Adam, for four values of the learning rate ($10^{-3}$, $10^{-2}$, $10^{-1}$ and $3\cdot10^{-1}$ for SGD; $10^{-4}$, $10^{-3}$, $10^{-2}$ and $10^{-1}$ for Adam). Which optimizer is the most sensitive to the learning rate?

```python
def trial(make_opt):
    set_seed(0)
    m = nn.Sequential(nn.Linear(784, 64), nn.ReLU(), nn.Linear(64, 10))
    return train_model(m, xt_p, yt, xv_p, yv, epochs=6, optimizer=make_opt)["acc_val"][-1]

lr_sgd, lr_adam = [1e-3, 1e-2, 1e-1, 3e-1], [1e-4, 1e-3, 1e-2, 1e-1]
tab = pd.DataFrame({
    "SGD rate": [f"{l:g}" for l in lr_sgd], "SGD": [trial(lambda p, l=l: torch.optim.SGD(p, lr=l)) for l in lr_sgd],
    "SGD + momentum": [trial(lambda p, l=l: torch.optim.SGD(p, lr=l, momentum=0.9)) for l in lr_sgd],
    "Adam rate": [f"{l:g}" for l in lr_adam], "Adam": [trial(lambda p, l=l: torch.optim.Adam(p, lr=l)) for l in lr_adam]})
print(tab.round(3).to_string(index=False))
```
<!--output-->
```text
SGD rate   SGD  SGD + momentum Adam rate  Adam
   0.001 0.171           0.670    0.0001 0.768
    0.01 0.690           0.888     0.001 0.907
     0.1 0.892           0.908      0.01 0.917
     0.3 0.916           0.920       0.1 0.838
```


**Solution.** Depending on the learning rate, validation accuracy ranges from 17.1% to 91.6% for plain SGD, from 67.0% to 92.0% for SGD with momentum, and from 76.8% to 91.7% for Adam. **Plain SGD** is the most sensitive: with too small a learning rate ($10^{-3}$), it has learned almost nothing in 6 epochs, and it reaches its best level only with the largest rate we tried. **Momentum** clearly speeds up learning at small rates. **Adam** gives good results over a wider range (from $10^{-3}$ to $10^{-2}$ here), but it is **not insensitive**: a rate of $10^{-4}$ is too slow for 6 epochs, and a rate of $10^{-1}$ degrades the validation accuracy. Remember: Adam makes tuning the learning rate **less delicate**, not unnecessary.

### Application 1.3 — Early stopping and weight penalty (section 1.1.8)

**Problem.** On only 1,000 training images, train a 784-256-128-10 network for 40 epochs, with (a) nothing, (b) a weight penalty (`weight_decay`), (c) early stopping (patience 5). Compare the training, validation and test accuracy.

```python
def large_model():
    set_seed(0); return nn.Sequential(nn.Linear(784, 256), nn.ReLU(), nn.Linear(256, 128), nn.ReLU(), nn.Linear(128, 10))

results = {}
for name, args in {"nothing": {}, "weight penalty": {"wd": 1e-3}, "early stopping": {"patience": 5}}.items():
    m = large_model(); h = train_model(m, xt_p[:1000], yt[:1000], xv_p, yv, epochs=40, lr=1e-3, **args)
    results[name] = (len(h["loss"]), h["acc_train"][-1], accuracy(m, xv_p, yv), accuracy(m, xte_p, yte))
print(pd.DataFrame(results, index=["epochs", "train", "val", "test"]).T.round(3).to_string())
```
<!--output-->
```text
                epochs  train    val   test
nothing           40.0  1.000  0.885  0.890
weight penalty    40.0  1.000  0.874  0.883
early stopping    14.0  0.977  0.889  0.876
```


**Solution.** With nothing, the network memorizes the 1,000 images (100.0% in training) and gets 89.0% on the test set. The weight penalty gives 88.3%; early stopping, which stops after 14 epochs, 87.6%. The gaps between these three rows are of the order of the **noise of one seed** (see section 1.1.8: several seeds are needed to conclude); the solid lesson is that the gap between training and test **reveals** the overfitting, and that early stopping saves computation.

### Application 1.4 — A convolution written by hand (section 1.2.2)

**Problem.** Write a $3\times3$ convolution without padding, using two loops; check it against `torch.nn.functional.conv2d`, then apply to a real MNIST digit the vertical edge filter of section 1.2.2 and the horizontal edge filter (its transpose).

```python
import torch.nn.functional as Fn
def convolution(image, K):
    k = K.shape[0]; n = image.shape[0] - k + 1
    output = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            output[i, j] = (image[i:i + k, j:j + k] * K).sum()
    return output

V = np.array([[-1, 0, 1]] * 3, dtype=float); H = V.T                  # vertical edges, horizontal edges
digit = xte[0, 0].numpy()
ref = Fn.conv2d(xte[:1], torch.tensor(V, dtype=torch.float32).reshape(1, 1, 3, 3))[0, 0].numpy()
print("identical to PyTorch:", np.allclose(convolution(digit, V), ref, atol=1e-5), "| output size:", convolution(digit, V).shape)
```
<!--output-->
```text
identical to PyTorch: True | output size: (26, 26)
```


![A test digit, then the maps obtained with the vertical filter and the horizontal filter: the first highlights the vertical strokes, the second the horizontal strokes.](figures/ch01-workbook-convolution.png)

**Solution.** The convolution written by hand is identical to PyTorch's (check: `True`). The output is $26\times26$: $28-3+1$. The colors of the figure show that each filter responds to transitions in one given orientation (positive in red, negative in blue): this is the kind of detector that the book's 8 filters learn on their own.

### Application 1.5 — Measuring the effect of data augmentation (section 1.2.6)

**Problem.** Train a small convolutional network on 2,000 images, with and without augmentation (each image is duplicated with a random shift of $-3$ to $+3$ pixels in each direction). Evaluate it on the test set, then on the test set shifted horizontally by 3 pixels.

```python
def small_cnn():
    set_seed(0); return nn.Sequential(nn.Conv2d(1, 8, 3), nn.ReLU(), nn.MaxPool2d(2), nn.Conv2d(8, 16, 3), nn.ReLU(), nn.MaxPool2d(2), nn.Flatten(), nn.Linear(400, 10))

def shifted(x, g):
    gen = torch.Generator().manual_seed(g)
    return torch.stack([torch.roll(im, shifts=tuple(torch.randint(-3, 4, (2,), generator=gen).tolist()), dims=(1, 2)) for im in x])

x2, y2 = xt[:2000], yt[:2000]
x2a, y2a = torch.cat([x2, shifted(x2, 1)]), torch.cat([y2, y2])
rows = {}
for name, (x_, y_) in {"without augmentation": (x2, y2), "with augmentation": (x2a, y2a)}.items():
    m = small_cnn(); train_model(m, x_, y_, xv, yv, epochs=8, lr=3e-3)
    rows[name] = (accuracy(m, xte, yte), accuracy(m, torch.roll(xte, 3, dims=3), yte))
print(pd.DataFrame(rows, index=["test", "test shifted by 3 px"]).T.round(3).to_string())
```
<!--output-->
```text
                       test  test shifted by 3 px
without augmentation  0.902                 0.532
with augmentation     0.944                 0.874
```


**Solution.** Without augmentation: 90.2% on the test set and 53.2% on the shifted test set. With augmentation: 94.4% and 87.4%. The gain is **spectacular on the shifted images** (from 53.2% to 87.4%): during training, the network has seen the situations it meets in the test. It can also be seen, more modestly, on the unshifted test set, because augmentation also doubles the number of examples of a dataset of only 2,000 images (a single seed here: remember only the order of magnitude).

### Application 1.6 — LSTM or GRU? Short window or long? (section 1.3.4)

**Problem.** Go back to the book's forecast of daily sales (training 2023-2024, test 2025). Compare an LSTM and a GRU with 16 units, with a window of 7 then 28 days, over two seeds. Report the number of parameters and the mean absolute error (MAE) in dollars.

```python
vd = pd.read_csv("data/daily_sales.csv", parse_dates=["date"]); vd["ly"] = np.log(vd.sales)
tr_i, te_i = vd[vd.date < "2025-01-01"].index, vd[vd.date >= "2025-01-01"].index
mu, sg = vd.ly[tr_i].mean(), vd.ly[tr_i].std(); z = ((vd.ly - mu) / sg).values
promo = vd.promo.values.astype(float); doy = vd.date.dt.dayofyear.values; dow = np.eye(7)[vd.weekday.values]

def datasets(W, idx):
    X = np.stack([np.column_stack([z[i - W:i], promo[i - W:i]]) for i in idx])
    C = np.column_stack([promo[idx], dow[idx], np.sin(2 * np.pi * doy[idx] / 365), np.cos(2 * np.pi * doy[idx] / 365)])
    return [torch.tensor(a, dtype=torch.float32) for a in (X, C, z[idx])]

class Forecaster(nn.Module):
    def __init__(self, cell):
        super().__init__(); self.rnn = cell(2, 16, batch_first=True); self.head = nn.Sequential(nn.Linear(26, 16), nn.ReLU(), nn.Linear(16, 1))
    def forward(self, f, c): return self.head(torch.cat([self.rnn(f)[0][:, -1], c], 1)).squeeze(1)
```

```python
def evaluate(cell, W, g):
    Xa, Ca, ya = datasets(W, [i for i in tr_i if i >= 28]); Xb, Cb, _ = datasets(W, list(te_i))
    set_seed(g); m = Forecaster(cell); opt = torch.optim.Adam(m.parameters(), 2e-3)
    for e in range(25):
        perm = torch.randperm(len(Xa))
        for i in range(0, len(Xa), 64):
            idx = perm[i:i + 64]; opt.zero_grad(); nn.functional.mse_loss(m(Xa[idx], Ca[idx]), ya[idx]).backward(); opt.step()
    with torch.no_grad(): p = np.exp(m.eval()(Xb, Cb).numpy() * sg + mu)
    return n_parameters(m), float(np.mean(np.abs(vd.sales.values[te_i] - p)))

res = {(n, W): [evaluate(c, W, g) for g in (0, 1)] for n, c in [("LSTM", nn.LSTM), ("GRU", nn.GRU)] for W in (7, 28)}
print(pd.DataFrame({f"{n}, window {W}": [v[0][0], round(np.mean([a[1] for a in v]), 2)] for (n, W), v in res.items()}, index=["parameters", "MAE ($)"]).T.to_string())
```
<!--output-->
```text
                 parameters  MAE ($)
LSTM, window 7       1729.0    21.36
LSTM, window 28      1729.0    21.40
GRU, window 7        1409.0    21.03
GRU, window 28       1409.0    20.84
```


**Solution.** The GRU has **1,409** parameters against **1,729** for the LSTM (three gate blocks instead of four). The mean MAEs (2 seeds) are \$21.36 (LSTM, 7-day window), \$21.40 (LSTM, 28 days), \$21.03 (GRU, 7 days) and \$20.84 (GRU, 28 days). With only two seeds, small gaps cannot be interpreted; what counts is the **order of magnitude** (these MAEs, obtained with 25 epochs, are slightly higher than the book's, obtained with 40) and the rule: at similar performance, take the simpler model.

### Application 1.7 — Reading degraded invoices: OCR and tilt (section 1.5)

**Problem.** Generate eight synthetic invoices with Pillow, tilt each image by an angle of 0°, 5°, 10° or 15° and measure Tesseract's character error rate (CER). Does straightening the image by the known angle (in practice, we estimate it) improve the reading?

```python
from PIL import Image, ImageDraw, ImageFont
import pytesseract
from rapidfuzz.distance import Levenshtein
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
rng = np.random.default_rng(1)

def invoice(i):
    lines = [f"INVOICE No. 2025-{i:04d}", f"Customer: City {chr(65 + i % 8)}", f"Item A{i % 9 + 1} x{i % 3 + 1}   ${rng.uniform(5, 120):.2f}", f"TOTAL: ${rng.uniform(20, 400):.2f}"]
    im = Image.new("L", (620, 170), 255); dr = ImageDraw.Draw(im)
    for k, l in enumerate(lines): dr.text((15, 10 + 36 * k), l, font=font, fill=0)
    return im, "\n".join(lines)

def cer(read, truth): return Levenshtein.distance(read, truth) / len(truth)
data = [invoice(i) for i in range(1, 9)]
tab = {}
for ang in (0, 5, 10, 15):
    raw = [cer(pytesseract.image_to_string(im.rotate(ang, fillcolor=255), lang="eng").strip(), t) for im, t in data]
    fixed = [cer(pytesseract.image_to_string(im.rotate(ang, fillcolor=255).rotate(-ang, fillcolor=255), lang="eng").strip(), t) for im, t in data]
    tab[ang] = (np.mean(raw), np.mean(fixed))
print(pd.DataFrame(tab, index=["CER tilted", "CER straightened"]).T.round(3).to_string())
```
<!--output-->
```text
    CER tilted  CER straightened
0        0.041             0.041
5        0.082             0.041
10       1.000             0.156
15       1.000             0.235
```


**Solution.** At 0° the CER is 0.041. It increases with the tilt: 0.082 at 5°, then **1.000 at 10°** and at 15° (Tesseract no longer recognizes anything: a CER of 1 means that the text read is entirely wrong or missing). Straightening before reading brings the CER down to 0.041 (5°), 0.156 (10°) and 0.235 (15°). At 5°, straightening recovers the quality of the original image; beyond that it is not perfect: the tilted image has lost its corners (the rotation did not enlarge the frame) and interpolation softens the characters, hence a CER still higher than that of the original image. In practice, the angle is **estimated** (from the direction of the lines of text); this preprocessing step often pays off more than changing the OCR engine.

### Application 1.8 — Network or boosting: the effect of data size (section 1.6)

**Problem.** On the customers of Volume III, compare the AUC of a network with embeddings and of a `HistGradientBoosting` model for training sizes of 500, 1,500, 4,500 and 9,000 customers (fixed test set of 3,000 customers, three seeds for the network). Does the network catch up with boosting as the data grow?

```python
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler
cl = pd.read_csv("data/customers_ml.csv"); yc = cl.churn_90d.values
cats = ["city", "acquisition_channel", "device", "preferred_category"]
nums = [k for k in cl.columns if k not in cats + ["customer_id", "churn_90d", "spend_6m", "true_segment", "orders_after_target"]]
codes = np.column_stack([pd.Categorical(cl[k].fillna("missing")).codes for k in cats]).astype(np.int64)
ncat = [int(codes[:, i].max()) + 1 for i in range(len(cats))]
N = cl[nums]; miss = N.isna().astype(float).loc[:, N.isna().any()].values
X_hgb = pd.concat([N, pd.DataFrame(codes, columns=cats)], axis=1)
test = np.arange(9000, 12000); score = {}
```

```python
class Net(nn.Module):
    def __init__(self, d):
        super().__init__(); self.e = nn.ModuleList([nn.Embedding(n, min(8, n)) for n in ncat])
        self.f = nn.Sequential(nn.Linear(sum(min(8, n) for n in ncat) + d, 64), nn.ReLU(), nn.Linear(64, 1))
    def forward(self, xn, xc): return self.f(torch.cat([e(xc[:, i]) for i, e in enumerate(self.e)] + [xn], 1)).squeeze(1)

def network_auc(n, g):
    tr = np.arange(n); A = N.fillna(N.iloc[tr].median()); sc = StandardScaler().fit(A.iloc[tr])
    Z = torch.tensor(np.column_stack([sc.transform(A), miss]), dtype=torch.float32); C = torch.tensor(codes)
    set_seed(g); m = Net(Z.shape[1]); opt = torch.optim.Adam(m.parameters(), 2e-3); yt_ = torch.tensor(yc, dtype=torch.float32)
    for e in range(25):
        perm = torch.randperm(n)
        for i in range(0, n, 128):
            idx = perm[i:i + 128]; opt.zero_grad(); nn.functional.binary_cross_entropy_with_logits(m(Z[idx], C[idx]), yt_[idx]).backward(); opt.step()
    with torch.no_grad(): return roc_auc_score(yc[test], m.eval()(Z[test], C[test]).numpy())

for n in (500, 1500, 4500, 9000):
    hg = HistGradientBoostingClassifier(random_state=0, categorical_features=[X_hgb.columns.get_loc(c) for c in cats]).fit(X_hgb.iloc[:n], yc[:n])
    score[n] = (roc_auc_score(yc[test], hg.predict_proba(X_hgb.iloc[test])[:, 1]), np.mean([network_auc(n, g) for g in range(3)]))
print(pd.DataFrame(score, index=["boosting", "network"]).T.round(4).to_string())
```
<!--output-->
```text
      boosting  network
500     0.8439   0.8277
1500    0.8713   0.8505
4500    0.8834   0.8680
9000    0.8951   0.8743
```


**Solution.**

| Training customers | AUC of boosting | AUC of the network | Gap |
|---|---|---|---|
| 500 | 0.844 | 0.828 | 0.016 |
| 1,500 | 0.871 | 0.851 | 0.021 |
| 4,500 | 0.883 | 0.868 | 0.015 |
| 9,000 | 0.895 | 0.874 | 0.021 |

Both methods improve with the data, but **the gap does not shrink**: the network does not catch up with boosting in this range of sizes. A curve that closed in as the volume grew would be the usual signature of deep learning, which benefits more than trees do from abundant data; here, at 9,000 customers, we are not there. With a fixed test set of 3,000 customers and three seeds, the gap between the two methods carries an uncertainty of a few thousandths of AUC: a steady gap of about 0.02 is therefore beyond the noise, but the small variations of this gap from one size to the next cannot be interpreted.

## Exercises

### Exercise 1.1 ⭐ — The gradient of softmax (section 1.1.4)

A network produces the scores ("logits") $\mathbf z=(2,\,1,\,0)$ for three classes; the true class is the first. (a) Compute the softmax probabilities $\mathbf p$. (b) Compute the cross-entropy loss $L=-\ln p_1$. (c) Show that $\partial L/\partial z_k=p_k-y_k$ (where $y_k$ is 1 for the true class, 0 otherwise), and give the gradient numerically.

### Exercise 1.2 ⭐ — Counting the parameters (sections 1.1.3 and 1.2.5)

(a) A dense 784-256-128-10 network: how many parameters? (b) A convolutional network: a convolution with 16 $5\times5$ filters on a 1-channel image, then a convolution with 32 $3\times3$ filters, then a dense layer with 10 outputs applied to 32 flattened $4\times4$ maps: how many parameters?

### Exercise 1.3 ⭐⭐ — Backpropagation with a ReLU (section 1.1.5)

A network with one input, two hidden neurons (ReLU) and a linear output, with the squared loss $L=\tfrac12(\hat y-y)^2$. Input $x=2$, target $y=1$. Hidden layer: weights $w=(0.5,\,-1)$, biases $b=(0.1,\,0.2)$. Output: weights $v=(1.5,\,0.5)$, bias $c=0$. Compute the forward pass, then all the gradients, including the gradient with respect to $w_2$. What is it equal to, and why?

### Exercise 1.4 ⭐ — Choosing an activation (section 1.1.2)

For each situation, choose the suitable output and loss, and justify in one sentence: (a) predicting whether a customer churns (yes/no); (b) predicting the digit in an image (10 mutually exclusive classes); (c) predicting tomorrow's sales in dollars; (d) labeling an article with several possible topics at once.

### Exercise 1.5 ⭐⭐ — "Inverted" dropout (section 1.1.8)

We apply dropout with probability $p=0.5$ to $\mathbf a=(1,\,2,\,3,\,4)$: each value is set to zero with probability $p$, and the values kept are **multiplied by $1/(1-p)$**. (a) Why this scaling? (b) Check by simulation (10,000 draws) that the expected value of the output is $\mathbf a$. (c) What does dropout do at prediction time?

### Exercise 1.6 ⭐ — Output size of a convolution (section 1.2.2)

A $64\times64$ image goes through: a $5\times5$ convolution (stride 1, no padding), a $2\times2$ pooling, a $3\times3$ convolution with padding 1, a $2\times2$ pooling, a $3\times3$ convolution with stride 2 and no padding. Give the size after each step.

### Exercise 1.7 ⭐⭐ — The receptive field (section 1.2.4)

Same network as in exercise 1.6. What is the **receptive field** (in pixels of the image) of a neuron located after the third convolution? Recall the recurrence: at each layer with filter $k$ and stride $s$, the field becomes $r\leftarrow r+(k-1)\,j$, then the "jump" becomes $j\leftarrow j\,s$ (at the start, $r=1$ and $j=1$).

### Exercise 1.8 ⭐⭐ — One LSTM step by hand (section 1.3.3)

An LSTM with one unit, input $x=-1$, $h_{t-1}=0$, $c_{t-1}=1$. Weights (input, state, bias): input gate $(1;\,0;\,0)$, forget gate $(0;\,0;\,2)$, candidate $(1;\,0;\,0)$, output gate $(0;\,0;\,0)$. Compute the gates, $c_t$ and $h_t$. What does this LSTM do with its memory?

### Exercise 1.9 ⭐ — The seasonal naive forecast by hand (section 1.3.4)

The sales of two weeks are: week 1 = (10, 12, 11, 13, 15, 20, 14) and week 2 = (11, 13, 10, 14, 16, 22, 13). Forecast week 2 with the seasonal naive method (same day, previous week). Compute the mean absolute error, and compare it with that of the "yesterday" naive forecast.

### Exercise 1.10 ⭐ — The bug in the loop (section 1.4.3)

A student writes a training loop and forgets `optimizer.zero_grad()`. (a) What happens to the gradients from one batch to the next? (b) Show it on a minimal example: a single parameter $w=1$, the loss $L=3w$ computed and backpropagated three times in a row.

### Exercise 1.11 ⭐ — The character error rate (section 1.5)

The true line is `INVOICE No 2025`. Tesseract read `INVOICF No 2O25` (the letter O instead of the digit 0). Compute the Levenshtein edit distance and the CER. What would the CER be if the reading had instead simply **dropped** the space between `No` and `2025`?

### Exercise 1.12 ⭐ — Choosing the method (sections 1.2 to 1.6)

For each case, say whether you would start with a neural network, and which one: (a) 5,000 product photos to sort into 12 departments; (b) a table of 20,000 customers, 40 columns, predicting churn; (c) the weekly sales forecast of 3,000 products; (d) 200 scanned invoices per month to be entered automatically.

## Solutions

### Solution 1.1


(a) $p_k=e^{z_k}/\sum_j e^{z_j}$: $\mathbf p=(0.6652,\ 0.2447,\ 0.0900)$. (b) $L=-\ln p_1=0.4076$. (c) With $L=-z_1+\ln\sum_j e^{z_j}$, the derivative with respect to $z_k$ is $-y_k+e^{z_k}/\sum_j e^{z_j}=p_k-y_k$. Numerically: $(p_1-1,\ p_2,\ p_3)=(-0.3348,\ 0.2447,\ 0.0900)$; the three components sum to zero, and PyTorch finds the same values (check: `True`).

### Solution 1.2


(a) $784\times256+256=200{,}960$, then $256\times128+128=32{,}896$, then $128\times10+10=1{,}290$: **235,146** in total. (b) First convolution: $16\times(1\times5\times5+1)=416$; second: $32\times(16\times3\times3+1)=4{,}640$; dense layer: $(32\times4\times4)\times10+10=5{,}130$; **10,186** in total. Both counts are confirmed by `n_parameters`. Note: convolutions have very few parameters for the size of what they process; the final dense layer weighs the most.

### Solution 1.3


Forward pass: $z=(1.10,\ -1.80)$, ReLU activations $a=(1.10,\ 0.00)$, output $\hat y=1.5\times1.10+0.5\times0=1.65$, loss $L=0.211$. Backward pass: $\partial L/\partial\hat y=\hat y-y=0.65$, which is also $\partial L/\partial c$; output gradients $\partial L/\partial v=(0.715,\ 0.000)$; for the hidden neurons, the signal is multiplied by the output weight, then by the derivative of the ReLU (1 if $z>0$, otherwise 0): $\partial L/\partial b=(0.975,\ 0.000)$ and $\partial L/\partial w=(1.950,\ 0.000)$. The gradient with respect to $w_2$ is **zero**: neuron 2 is "off" ($z_2<0$), so no signal passes through it; it will not move for this example. This is the risk of the ReLU ("dead" neurons), against which He initialization and a reasonable learning rate offer protection.

### Solution 1.4

(a) **One output, sigmoid, binary cross-entropy**: a probability for the "churns" class. (b) **Ten outputs, softmax, cross-entropy**: probabilities that sum to 1 for mutually exclusive classes. (c) **One linear output** (no activation), squared or absolute loss: a real value, not bounded. (d) **One sigmoid per topic**, binary cross-entropy for each output: the topics do not exclude one another, so no softmax.

### Solution 1.5


(a) If we merely cut half of the values, the sum received by the next layer would be, on average, **halved** during training, but not at prediction time. Scaling by $1/(1-p)$ compensates: the **expected value** of each output is $a\cdot(1-p)\cdot\frac1{1-p}=a$. (b) The simulated mean of the output is $(1.00,\ 2.04,\ 2.97,\ 4.00)$: this is $\mathbf a$, up to simulation error. (c) At prediction time, dropout is **switched off** (`model.eval()`): all the units are active, with no further scaling, thanks to the compensation made during training.

### Solution 1.6


With $\lfloor(n+2p-k)/s\rfloor+1$: $64\to60$ ($5\times5$ conv.) $\to30$ (pooling) $\to30$ ($3\times3$ conv. with padding, the size is preserved) $\to15$ (pooling) $\to7$ ($3\times3$ conv. with stride 2).

### Solution 1.7


We apply the recurrence layer by layer: a field of 5 pixels after the first convolution, 6 after the first pooling, 10 after the second convolution, 12 after the second pooling, then **20** after the third convolution: a square 20 pixels on a side, on a $64\times64$ image. A neuron of the last layer therefore sees an area nearly a third as wide as the image, while each filter is only $3\times3$ or $5\times5$: this is the effect of stacking.

### Solution 1.8


Gates: input $i=\sigma(-1)=0.269$, forget $f=\sigma(2)=0.881$, output $o=\sigma(0)=0.500$; candidate $g=\tanh(-1)=-0.762$. Memory: $c_t=f\cdot1+i\cdot g=0.676$; state: $h_t=o\cdot\tanh(c_t)=0.294$. The forget gate is close to 1: most of the memory (1) is kept; the new (negative) information takes a little away from it. This is the "stable memory" behavior that makes it possible to connect distant moments.

### Solution 1.9


The seasonal naive forecast predicts week 1 for week 2: the absolute errors are $(1,1,1,1,1,2,1)$, hence an MAE of **1.14**. The "yesterday" naive forecast predicts each day by the day before; its MAE is **4.14**, much larger, because it ignores the weekly rhythm (Saturday is strong, Sunday weaker). This is why the **seasonal** naive forecast is the right baseline here.

### Solution 1.10


(a) By default, PyTorch **adds** the new gradients to those already there: without `zero_grad()`, each step uses the sum of the gradients of all the previous batches, and training can diverge or behave erratically. (b) With $L=3w$, the gradient is 3 at each calculation; but the field `w.grad` takes the values 3, 6 then 9: it **accumulates**. (This accumulation is sometimes useful, to simulate large batches, but it must be intended.)

### Solution 1.11


The true line has 15 characters. The reading contains two substitutions (E→F, 0→O): the Levenshtein distance is 2 and the CER is 2/15 = **0.133**. If only the space had been dropped, that would be a single deletion: distance 1, CER 0.067. The CER counts errors of any type, but does not say how serious they are: a `0` read as `O` in an amount is far more serious than a missing space; in practice we add business checks (is the total the sum of the lines?).

### Solution 1.12

(a) **Yes, a convolutional network**, but above all **by transfer**: with 5,000 photos, we reuse a pretrained network and train only the end of it (section 1.5). (b) **No**: logistic regression, then boosting; a network with embeddings will be just one more attempt, rarely better (section 1.6). (c) **Maybe**: with thousands of series, a global model (a single network for all the series) becomes attractive, but **after** the classical baselines (seasonal naive, boosting on lags). (d) **An existing OCR engine** (Tesseract or an equivalent service), with preprocessing and business checks; training a recognition network on 200 documents a month makes no sense.


---

# Chapter 2: NLP and Language Models — exercises and applications

> 🧭 This workbook chapter goes with chapter 2 of the book. The **applications** go through, step by step, on the shop's reviews, the calculations that the book only summarized (TF-IDF, attention, decoding, BPE, semantic search, RAG); the **exercises** are first worked by hand, and their **solutions** come at the end. Each exercise names the section of the book that it practices. All the models run offline on an ordinary computer.

## Setup

A single cell loads the libraries and the 8,000 reviews (simulated, generated from sentence templates: see the book, introduction of the chapter), splits the clear-cut reviews (positive: rating ≥ 4, negative: rating ≤ 2) into training (75%) and test (25%), and fits the **baseline** of section 2.1.4: TF-IDF (words and pairs of words) + logistic regression. The applications that follow reuse its names: `reviews` (all the reviews), `tr`, `te` (training, test), `vec` and `model` (the baseline), and `tools.PROBES` (48 sentences written by hand, outside the templates, with their labels `tools.Y_PROBES`). The module `tools_ch02`, in the `build/` folder, contains the tools of the chapter (tokenization, mini-transformer, decoding); its functions are meant to be read.

```python
import sys, warnings, math, os
import numpy as np, pandas as pd, torch
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import tools_ch02 as tools
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

torch.set_num_threads(2)
reviews = tools.label_slices(tools.load_reviews())
d = tools.polarity(reviews)
tr, te = train_test_split(d, test_size=0.25, random_state=0, stratify=d["y"])
vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2)
model = LogisticRegression(max_iter=3000, C=3).fit(vec.fit_transform(tr["text"]), tr["y"])
acc_te = model.score(vec.transform(te["text"]), te["y"])
acc_pr = ((model.predict(vec.transform(tools.PROBES))) == tools.Y_PROBES).mean()
print(len(reviews), len(tr), len(te), "| test accuracy:", round(acc_te, 3), "| on the 48 sentences outside the templates:", round(acc_pr, 3))
```
<!--output-->
```text
8000 5074 1692 | test accuracy: 0.941 | on the 48 sentences outside the templates: 0.583
```

The corpus test gives about 94%, and the handwritten sentences about 58%: this is the gap that the book explains in section 2.1.5.

## Applications

### Application 2.1 — From text to TF-IDF, without a library

*Sections 2.1.1 to 2.1.3 of the book.* **Goal**: redo TF-IDF **from scratch** (tokens, counts, idf, weights, cosine), then check that the `scikit-learn` variant gives the same idea with different values, and that our from-scratch version classifies just as well.

**Step 1 — Tokens and vocabulary.** We split each review into tokens with `tools.tokenize` (lowercase, apostrophe kept), then we build the vocabulary of the words present in at least two reviews.

```python
from collections import Counter
tokens_tr = [tools.tokenize(t) for t in tr["text"]]
df_words = Counter(w for j in tokens_tr for w in set(j))                    # number of documents containing each word
vocab = sorted(w for w, n in df_words.items() if n >= 2)
index = {w: i for i, w in enumerate(vocab)}
print(len(vocab), "words; example of a split:", tokens_tr[0][:8])
```
<!--output-->
```text
303 words; example of a split: ['overall', 'usual', 'price', 'for', 'this', 'kind', 'of', 'item']
```

**Step 2 — The TF-IDF matrix.** For each document, $\text{tf}=n_{t,d}/|d|$; for each word, $\text{idf}=\ln(N/\text{df})$; the weight is their product.

```python
N = len(tokens_tr)
idf = np.array([math.log(N / df_words[w]) for w in vocab])
def tfidf(tokens):
    x = np.zeros(len(vocab))
    for w, n in Counter(tokens).items():
        if w in index:
            x[index[w]] = n / len(tokens) * idf[index[w]]
    return x
X_tr = np.array([tfidf(j) for j in tokens_tr])
X_te = np.array([tfidf(tools.tokenize(t)) for t in te["text"]])
top = np.argsort(-idf)[:3]; low = np.argsort(idf)[:3]
print("rarest words:", [vocab[i] for i in top], "| most frequent:", [vocab[i] for i in low])
```
<!--output-->
```text
rarest words: ['y', 'wsa', 'abd'] | most frequent: ['the', 'not', 'is']
```

**Step 3 — Classifying with our TF-IDF.**

```python
m0 = LogisticRegression(max_iter=3000, C=30).fit(X_tr, tr["y"])
print("accuracy (TF-IDF from scratch, words only):", round(m0.score(X_te, te["y"]), 3))
```
<!--output-->
```text
accuracy (TF-IDF from scratch, words only): 0.946
```

**Step 4 — The cosine between two reviews.** The review closest to a given review, among the first 500 of the training set.

```python
def cos(a, b):
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12))
q = 0
sims = [cos(X_tr[q], X_tr[i]) for i in range(1, 500)]
neighbor = 1 + int(np.argmax(sims))
print("review:", tr["text"].iloc[q][:70], "\nneighbor:", tr["text"].iloc[neighbor][:70], "| cosine", round(max(sims), 3))
```
<!--output-->
```text
review: Overall, usual price for this kind of item. Nothing broken, everything 
neighbor: Service was okay. Usual price for this kind of item. | cosine 0.655
```

The rarest words are not the most useful for classifying: they are **typos** (the smallest df). A `min_df` of 2 removes most of them. Our from-scratch TF-IDF, with the words only, does as well as the baseline with words and pairs of words (0.946 against 0.941, a gap of a few reviews): on this corpus, **pairs of words bring nothing**.

*Going further.* Add the pairs of words (bigrams) to your vocabulary and see whether the accuracy improves. Then replace `ln(N/df)` with the `scikit-learn` variant, $\ln\frac{1+N}{1+\text{df}}+1$, and compare.

### Application 2.2 — The baseline and the sentences outside the templates

*Sections 2.1.4 and 2.1.5 of the book.* **Goal**: see **where** the baseline goes wrong on the handwritten sentences, measure the share of unknown words, and write your own test sentences.

**Step 1 — The errors on the 48 sentences.**

```python
p = model.predict_proba(vec.transform(tools.PROBES))[:, 1]
wrong = [i for i in range(len(tools.PROBES)) if (p[i] > 0.5) != tools.Y_PROBES[i]]
print(len(wrong), "errors out of", len(tools.PROBES))
for i in wrong[:6]:
    print(f"   p(positive)={p[i]:.2f}  expected={tools.Y_PROBES[i]}  {tools.PROBES[i]}")
```
<!--output-->
```text
20 errors out of 48
   p(positive)=0.28  expected=1  I was not let down, far from it.
   p(positive)=0.40  expected=1  Unbeatable value for money.
   p(positive)=0.64  expected=0  Endless: three weeks to get a simple parcel.
   p(positive)=0.97  expected=0  Nothing worked, it is a scam.
   p(positive)=0.78  expected=0  The product came in pieces.
   p(positive)=0.78  expected=0  I bitterly regret ordering.
```

**Step 2 — The share of unknown words.** For each sentence, split the way the model does it, the proportion of its words that are missing from the learned vocabulary; we compare the sentences classified correctly and incorrectly (the natural hypothesis: the errors come from the unknown words).

```python
known = set(vec.vocabulary_)
split_words = vec.build_tokenizer()                         # the model's own split: it ignores one-letter words ("I", "a")
def unknown_share(s):
    j = split_words(s.lower())
    return np.mean([w not in known for w in j]) if j else 0.0
unk = np.array([unknown_share(s) for s in tools.PROBES])
ok = np.ones(len(tools.PROBES), bool); ok[wrong] = False
print("average share of unknown words: correct sentences", round(unk[ok].mean(), 3), "| wrong sentences", round(unk[~ok].mean(), 3))
```
<!--output-->
```text
average share of unknown words: correct sentences 0.43 | wrong sentences 0.39
```

**Step 3 — Your own sentences.** Write six sentences (3 positive, 3 negative) that use **no** template of the corpus, and test the baseline on them.

```python
my_sentences = ["Parcel received a week early, bravo.", "No worries, everything matches the description.", "A purchase I do not regret.",
                "Disappointing: the color has nothing to do with the photo.", "The seller never replied to my reminders.", "The item arrived cracked, this is unacceptable."]
my_y = np.array([1, 1, 1, 0, 0, 0])
pm = model.predict_proba(vec.transform(my_sentences))[:, 1]
for s, pp, yy in zip(my_sentences, pm, my_y):
    print(f"p(positive)={pp:.2f}  expected={yy}  {s}")
```
<!--output-->
```text
p(positive)=0.68  expected=1  Parcel received a week early, bravo.
p(positive)=0.93  expected=1  No worries, everything matches the description.
p(positive)=0.03  expected=1  A purchase I do not regret.
p(positive)=0.74  expected=0  Disappointing: the color has nothing to do with the photo.
p(positive)=0.69  expected=0  The seller never replied to my reminders.
p(positive)=0.40  expected=0  The item arrived cracked, this is unacceptable.
```

The share of unknown words is **high everywhere** (about 40% of the words, whether the sentence is classified correctly or not): it is therefore not enough to explain the errors. What counts is the **sign** carried by the few known words, which are often ambiguous ("nothing", "not", "it is"). A sentence made only of unknown words, such as "I bitterly regret ordering.", simply gets the verdict of the majority class: positive. On the six sentences that we wrote, the baseline is wrong in half of the cases: it has memorized only the vocabulary and the phrasing of the corpus.

*Going further.* Extend your set to 30 sentences and compute the uncertainty of the accuracy: the standard deviation of a proportion is $\sqrt{p(1-p)/n}$.

### Application 2.3 — Attention from scratch

*Sections 2.2.2 to 2.2.6 of the book.* **Goal**: write multi-head attention with nothing but `numpy`, compare it with PyTorch, and see the effect of the causal mask.

**Step 1 — One head, with arbitrary projections.** Four tokens of dimension 4, projections $W_Q,W_K,W_V$ drawn at random.

```python
rng = np.random.default_rng(0)
n, d = 4, 4
X = rng.standard_normal((n, d))
Wq, Wk, Wv = (rng.standard_normal((d, d)) for _ in range(3))
def softmax_rows(S):
    e = np.exp(S - S.max(axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)
Q, K, V = X @ Wq, X @ Wk, X @ Wv
A = softmax_rows(Q @ K.T / np.sqrt(d))
output = A @ V
print(A.round(2)); print("row sums:", A.sum(axis=1))
```
<!--output-->
```text
[[0.03 0.01 0.31 0.65]
 [0.   0.   0.13 0.87]
 [0.07 0.08 0.24 0.61]
 [0.14 0.07 0.42 0.37]]
row sums: [1. 1. 1. 1.]
```

**Step 2 — Comparison with PyTorch.**

```python
import torch.nn.functional as F
ref = F.scaled_dot_product_attention(*(torch.tensor(M, dtype=torch.float64)[None] for M in (Q, K, V)))[0].numpy()
print("maximum gap with PyTorch:", float(np.abs(ref - output).max()))
```
<!--output-->
```text
maximum gap with PyTorch: 8.881784197001252e-16
```

**Step 3 — The causal mask.** We replace the scores of the upper triangular part with $-\infty$ before the softmax.

```python
S = Q @ K.T / np.sqrt(d)
S_masked = np.where(np.triu(np.ones((n, n), bool), 1), -np.inf, S)
A_c = softmax_rows(S_masked)
print(A_c.round(2))
```
<!--output-->
```text
[[1.   0.   0.   0.  ]
 [1.   0.   0.   0.  ]
 [0.18 0.2  0.62 0.  ]
 [0.14 0.07 0.42 0.37]]
```

**Step 4 — Several heads.** We split the dimensions into 2 heads of dimension 2, compute each attention, and concatenate.

```python
def head(X, Wq, Wk, Wv):
    q, k, v = X @ Wq, X @ Wk, X @ Wv
    return softmax_rows(q @ k.T / np.sqrt(q.shape[1])) @ v
h = 2
outputs = [head(X, Wq[:, i * 2:(i + 1) * 2], Wk[:, i * 2:(i + 1) * 2], Wv[:, i * 2:(i + 1) * 2]) for i in range(h)]
multi = np.concatenate(outputs, axis=1)
print(multi.shape, "| difference from the single head:", float(np.abs(multi - output).max()))
```
<!--output-->
```text
(4, 4) | difference from the single head: 2.9175532574183047
```

The rows sum to 1, the gap with PyTorch is of the order of $10^{-16}$, and the causal mask makes the matrix lower triangular: the first row looks only at the first token. The two heads of dimension 2 do **not** give back the single head of dimension 4: multi-head attention **is not** the same function as one wide head; it computes several independent attentions, which a last projection mixes together again.

*Going further.* Add the output projection $W_O$ and check that the number of parameters of the whole set $(W_Q,W_K,W_V,W_O)$ is $4d^2$.

### Application 2.4 — Training a mini-transformer, and questioning it

*Sections 2.2.5 to 2.2.8 of the book.* **Goal**: train the mini-transformer on a subsample, compare it with the baseline, and measure its **sensitivity to the order** of the words, which TF-IDF (without pairs of words) cannot have.

**Step 1 — Training on 2,000 reviews.**

```python
small = tr.sample(2000, random_state=0)
voc = tools.Vocabulary(small["text"].tolist(), min_freq=2)
mini = tools.train_classifier(small["text"].tolist(), small["y"].to_numpy(), voc, epochs=4)
p_te = tools.predict_class(mini, voc, te["text"].tolist())
print("parameters:", sum(p.numel() for p in mini.parameters()), "| test accuracy:", round(((p_te > 0.5) == te["y"].to_numpy()).mean(), 3))
```
<!--output-->
```text
parameters: 69842 | test accuracy: 0.931
```

**Step 2 — On the sentences outside the templates.**

```python
ps = tools.predict_class(mini, voc, tools.PROBES)
print("accuracy on the 48 sentences:", round(((ps > 0.5) == tools.Y_PROBES).mean(), 3))
```
<!--output-->
```text
accuracy on the 48 sentences: 0.521
```

**Step 3 — Sensitivity to order.** We shuffle the words of 300 test reviews and measure the average change in the predicted probability, for the mini-transformer and for a TF-IDF with words only.

```python
rng = np.random.default_rng(0)
sample = te["text"].iloc[:300].tolist()
shuffled = [" ".join(rng.permutation(t.split())) for t in sample]
vec1 = TfidfVectorizer(min_df=2).fit(tr["text"]); lr1 = LogisticRegression(max_iter=3000, C=3).fit(vec1.transform(tr["text"]), tr["y"])
gap_mini = np.abs(tools.predict_class(mini, voc, sample) - tools.predict_class(mini, voc, shuffled)).mean()
gap_tfidf = np.abs(lr1.predict_proba(vec1.transform(sample))[:, 1] - lr1.predict_proba(vec1.transform(shuffled))[:, 1]).mean()
print("average change in the probability: mini-transformer", round(gap_mini, 3), "| TF-IDF on words", round(gap_tfidf, 6))
```
<!--output-->
```text
average change in the probability: mini-transformer 0.002 | TF-IDF on words 0.0
```

The TF-IDF with words only is **perfectly insensitive** to order (no change at all: same bag of words). The mini-transformer is **almost** insensitive too (a change of a few thousandths): despite the positional encoding, it has learned, on this corpus where order brings little, to behave mostly like a bag of words. On the sentences outside the templates (52% correct), it does no better than the baseline (58%): attention does not replace pretraining (section 2.2.7). A model that can be sensitive to order is so only if **the data require it**.

*Going further.* Train with `layers=1` then `layers=3` and compare the accuracy and the number of parameters; measure the variation due to the seed (`seed=0, 1, 2`).

### Application 2.5 — Decoding from scratch

*Sections 2.3.3 and 2.3.4 of the book.* **Goal**: implement temperature, top-k and top-p on a small vocabulary, and check by simulation that the observed frequencies follow the probabilities.

**Step 1 — Temperature.** Five tokens, arbitrary scores.

```python
words = ["fast", "slow", "decent", "expensive", "perfect"]
z = np.array([2.0, 0.5, 1.2, -0.3, 1.8])
def probs(z, T=1.0):
    e = np.exp((z - z.max()) / T)
    return e / e.sum()
tab = pd.DataFrame({f"T={T}": probs(z, T) for T in (0.3, 1.0, 3.0)}, index=words).round(3)
tab.loc["entropy (bits)"] = [round(tools.entropy(probs(z, T)), 2) for T in (0.3, 1.0, 3.0)]
print(tab.to_string())
```
<!--output-->
```text
                T=0.3  T=1.0  T=3.0
fast            0.629  0.386  0.265
slow            0.004  0.086  0.161
decent          0.044  0.173  0.203
expensive       0.000  0.039  0.123
perfect         0.323  0.316  0.248
entropy (bits)  1.180  1.980  2.270
```

**Step 2 — Top-k and top-p.**

```python
def top_k(p, k):
    q = np.where(p >= np.sort(p)[-k], p, 0.0)
    return q / q.sum()
def top_p(p, threshold):
    order = np.argsort(-p); cum = np.cumsum(p[order])
    keep = order[: np.searchsorted(cum, threshold) + 1]
    q = np.zeros_like(p); q[keep] = p[keep]
    return q / q.sum()
p1 = probs(z)
print("top-2:", top_k(p1, 2).round(3), "| top-p 0.8:", top_p(p1, 0.8).round(3))
```
<!--output-->
```text
top-2: [0.55 0.   0.   0.   0.45] | top-p 0.8: [0.441 0.    0.198 0.    0.361]
```

**Step 3 — Checking by simulation.** We draw 100,000 tokens at $T=1$ and compare the frequencies with the probabilities.

```python
rng = np.random.default_rng(0)
draws = rng.choice(len(words), size=100000, p=p1)
freq = np.bincount(draws, minlength=len(words)) / len(draws)
print(pd.DataFrame({"theoretical": p1, "observed": freq}, index=words).round(3).to_string())
print("maximum gap:", round(float(np.abs(p1 - freq).max()), 4))
```
<!--output-->
```text
           theoretical  observed
fast             0.386     0.384
slow             0.086     0.088
decent           0.173     0.173
expensive        0.039     0.039
perfect          0.316     0.315
maximum gap: 0.0021
```

At $T=0.3$ the mass concentrates on the two best tokens ("fast" 0.63 and "perfect" 0.32; low entropy); at $T=3$, the distribution is close to uniform (entropy close to the maximum $\log_2 5\approx2.32$ bits). Top-p 0.8 keeps the most probable tokens until it reaches 80% of the mass: here three tokens, and their relative proportions are preserved.

*Going further.* Check that, as $T\to0$, the output tends to greedy decoding (a single token with probability 1), and that top-p = 1 changes nothing.

### Application 2.6 — BPE by hand

*Section 2.3.2 of the book.* **Goal**: train a BPE on the vocabulary of the reviews, then see how it splits a word it has never seen and a typo.

**Step 1 — The algorithm.** A word is a sequence of symbols ending with the mark `·`; at each step, we merge the most frequent pair of neighbors (weighted by the frequency of the words).

```python
def learn_bpe(word_freq, n_merges):
    corpus = {tuple(m) + ("·",): f for m, f in word_freq.items()}
    rules = []
    for _ in range(n_merges):
        pairs = Counter()
        for word, f in corpus.items():
            for a, b in zip(word, word[1:]):
                pairs[(a, b)] += f
        if not pairs:
            break
        a, b = max(pairs, key=pairs.get)
        rules.append((a, b))
        corpus = {merge(word, a, b): f for word, f in corpus.items()}
    return rules

def merge(word, a, b):
    out, i = [], 0
    while i < len(word):
        if i < len(word) - 1 and word[i] == a and word[i + 1] == b:
            out.append(a + b); i += 2
        else:
            out.append(word[i]); i += 1
    return tuple(out)
```

**Step 2 — Training on the reviews.** 200 merges on the words of the training reviews.

```python
word_freq = Counter(w for j in tokens_tr for w in j)
rules = learn_bpe(word_freq, 200)
print(rules[:8], "...", rules[-3:])
```
<!--output-->
```text
[('e', '·'), ('t', '·'), ('t', 'h'), ('y', '·'), ('d', '·'), ('e', 'r'), ('s', '·'), ('i', 'n')] ... [('in', 'd·'), ('with', 'out·'), ('k', 'ind·')]
```

**Step 3 — Splitting any word.** We apply the rules in the order in which they were learned.

```python
def split_word(word, rules):
    s = tuple(word) + ("·",)
    for a, b in rules:
        s = merge(s, a, b)
    return s
for word in ["delivery", "unbeatable", "delviery", "packaging"]:
    print(f"{word:11s} ->", " ".join(split_word(word, rules)))
```
<!--output-->
```text
delivery    -> delivery·
unbeatable  -> un b ea t ab le·
delviery    -> del v i er y·
packaging   -> packaging·
```

The frequent words ("delivery", "packaging") are reduced to a single symbol; a word **never seen**, such as "unbeatable", is split into **smaller pieces** that the BPE knows, without ever being "unknown"; the **typo** "delviery" is split into five short pieces ("del v i er y"). This is the big difference with a vocabulary of whole words.

*Going further.* Vary the number of merges (50, 200, 800) and plot the average number of tokens per word against this number.

### Application 2.7 — Semantic search with MiniLM

*Sections 2.4.2 and 2.2.7 of the book.* **Goal**: build a small search engine on 2,000 reviews with sentence embeddings, and compare it with TF-IDF.

**Step 1 — Encoding the reviews.** The model `paraphrase-multilingual-MiniLM-L12-v2` (118 M parameters) turns each review into a vector of 384 numbers; the vectors are normalized, so the dot product is the cosine.

```python
from sentence_transformers import SentenceTransformer
st = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", device="cpu")
corpus = reviews.sample(2000, random_state=1).reset_index(drop=True)
E = st.encode(corpus["text"].tolist(), batch_size=128, normalize_embeddings=True)
print(E.shape)
```
<!--output-->
```text
(2000, 384)
```

**Step 2 — Two engines.**

```python
tf = TfidfVectorizer(min_df=2).fit(corpus["text"]); X_c = tf.transform(corpus["text"])
def search(query, method, k=5):
    if method == "tfidf":
        s = (X_c @ tf.transform([query]).T).toarray()[:, 0]
    else:
        s = E @ st.encode([query], normalize_embeddings=True)[0]
    return np.argsort(-s)[:k]
for q in ["My parcel arrived very late", "I find this too expensive"]:
    print("Query:", q)
    for m in ("tfidf", "minilm"):
        print(f"   {m:7s}", [corpus['topic'][j] + "/" + str(corpus['rating'][j]) for j in search(q, m)])
```
<!--output-->
```text
Query: My parcel arrived very late
   tfidf   ['quality/2', 'service/2', 'delivery/1', 'delivery/2', 'service/2']
   minilm  ['delivery/1', 'delivery/1', 'service/2', 'delivery/2', 'price/2']
Query: I find this too expensive
   tfidf   ['price/2', 'price/1', 'price/1', 'price/1', 'delivery/1']
   minilm  ['price/1', 'price/2', 'price/1', 'price/1', 'quality/1']
```

**Step 3 — Precision at 5 on the book's 15 queries.** A result is **relevant** if its main topic is that of the query and its rating is ≤ 2.

```python
res = []
for tp, qs in tools.QUERIES.items():
    rel = set(np.where((corpus["topic"] == tp) & (corpus["rating"] <= 2))[0])
    for q in qs:
        res.append([tools.precision_at_k(search(q, m, 5), rel, 5) for m in ("tfidf", "minilm")])
res = np.array(res)
print("average precision at 5: TF-IDF", res[:, 0].mean().round(3), "| MiniLM", res[:, 1].mean().round(3), "| queries:", len(res))
```
<!--output-->
```text
average precision at 5: TF-IDF 0.493 | MiniLM 0.6 | queries: 15
```

On this subcorpus, MiniLM is **ahead** (0.60 against 0.49), as it is on the book's 8,000 reviews (0.72 against 0.61). But both figures lose about 12 points when the corpus changes, and the gap (11 points) is barely larger than its standard error (9 points, over 15 queries): the measurement is noisy. MiniLM finds reviews on the same **topic** even without a word in common, but it does not always respect the **tone**: about one in five of its on-topic results has a rating of 3 or more. And the measurement depends on the "main topic" label, which is imperfect for reviews that mix several topics.

*Going further.* Combine the two scores (for example the sum of the reciprocal ranks): does a **hybrid** search do better than each one alone?

### Application 2.8 — A minimal RAG

*Section 2.5.3 of the book.* **Goal**: build the chain *index → retrieve → build the prompt*, and evaluate each link. No generation model is used here: we are interested in what we send to the model.

**Step 1 — Knowledge base and questions.** Eight passages (invented) and nine questions, one of which has no answer in the base.

```python
BASE = ["Returns are accepted for 14 days after receipt, with the product in its original packaging.",
        "Shipping is free from $60 of purchases; below that, it costs $5.90.",
        "Customer service answers from Monday to Friday, 9 am to 5 pm, by email or by phone.",
        "The refund is made within 7 working days of receiving the return, to the original payment method.",
        "Standard delivery takes 3 to 5 working days; express delivery takes 24 hours for an extra $9.",
        "A product damaged on receipt is replaced free of charge if the claim is made within 48 hours with a photo.",
        "Gift cards are valid for one year and are non-refundable.",
        "Product A is guaranteed for two years against manufacturing defects."]
QUESTIONS = ["How long do I have to send an item back?", "From what amount is delivery free?",
             "When can I reach someone on the phone?", "How soon will I get my money back?",
             "Can I get my order the next day?", "My parcel arrived broken, what should I do?",
             "How long does the warranty on product A last?", "Can I get my money back on a gift card?", "What is the price of product A?"]
EXPECTED = [0, 1, 2, 3, 4, 5, 7, 6, None]
E_base = st.encode(BASE, normalize_embeddings=True); E_q = st.encode(QUESTIONS, normalize_embeddings=True)
scores = E_q @ E_base.T
rank = np.argsort(-scores, axis=1)
answerable = [i for i, a in enumerate(EXPECTED) if a is not None]
for k in (1, 3):
    print(f"hits at rank {k}:", sum(EXPECTED[i] in rank[i, :k] for i in answerable), "out of", len(answerable))
```
<!--output-->
```text
hits at rank 1: 6 out of 8
hits at rank 3: 7 out of 8
```

**Step 2 — Building the prompt.** We insert the three best passages, numbered so that the model can **cite** them, and the instruction to refuse if it does not know.

```python
def build_prompt(question, k=3):
    passages = "\n".join(f"[{n + 1}] {BASE[j]}" for n, j in enumerate(rank[QUESTIONS.index(question), :k]))
    return ("Answer the question in English from the passages below and cite the number of the passage used. "
            f"If the answer is not there, answer \"I don't know\".\n\nPassages:\n{passages}\n\nQuestion: {question}")
print(build_prompt(QUESTIONS[5]))
```
<!--output-->
```text
Answer the question in English from the passages below and cite the number of the passage used. If the answer is not there, answer "I don't know".

Passages:
[1] A product damaged on receipt is replaced free of charge if the claim is made within 48 hours with a photo.
[2] Shipping is free from $60 of purchases; below that, it costs $5.90.
[3] Standard delivery takes 3 to 5 working days; express delivery takes 24 hours for an extra $9.

Question: My parcel arrived broken, what should I do?
```

**Step 3 — Can we refuse with a threshold?** The best score of the question outside the base, compared with those of the questions that have an answer.

```python
best = scores.max(axis=1)
print("scores of the questions with an answer:", best[answerable].round(2))
print("score of the question outside the base:", best[8].round(2))
```
<!--output-->
```text
scores of the questions with an answer: [0.59 0.61 0.53 0.59 0.38 0.26 0.48 0.6 ]
score of the question outside the base: 0.36
```

The expected passage is in first position for 6 questions out of 8, and among the first three for 7: providing **three** passages rather than one makes up for some of the retrieval errors, not all of them (for "Can I get my order the next day?", the passage on express delivery comes only fourth). The question outside the base has a score **within the range of the questions that have an answer** (0.36, between 0.26 and 0.61): no threshold cleanly separates the two cases, and a generation model given these passages could **invent** an answer. Hence the citations and the refusal tests of the book (section 2.5.3).

*Going further.* Plug a generation model (SmolLM2, see the book) into `build_prompt`, and evaluate, on the nine questions, the share of correct answers **and** the share of justified refusals.

## Exercises

### Exercise 2.1 ⭐ — Stop words and negation (section 2.1.1)

1. In our training reviews, what proportion of the negative reviews contain the token "not", and what proportion of the positive ones?
2. Remove "not" from the text before vectorizing, and compare the accuracy of the baseline (TF-IDF on words only, logistic regression) with and without this removal.
3. Why is it dangerous for sentiment analysis to remove "not" as a stop word?

### Exercise 2.2 ⭐ — Stemming with an axe (section 2.1.1)

Write a function that removes the endings "-ment", "-ly", "-es" and "-s" from a word (if at least four letters remain). Apply it to "parcels", "parcel", "reasonably", "reasonable", "deliveries", "delivery". Which words are rightly grouped together? Which should be, but are not?

### Exercise 2.3 ⭐⭐ — The idf of `scikit-learn` (section 2.1.3)

Take three documents: "alpha beta", "alpha gamma" and "alpha delta". Compute by hand $\text{idf}(\text{alpha})$ and $\text{idf}(\text{beta})$ with $\ln(N/\text{df})$, then with the smoothed formula of `scikit-learn`, $\ln\frac{1+N}{1+\text{df}}+1$. Check with `TfidfVectorizer`. What property does the smoothed formula have for a word present in all the documents?

### Exercise 2.4 ⭐⭐ — The unknown words (section 2.1.5)

Among the 48 sentences outside the templates, what proportion of the **words** is missing from the vocabulary of the baseline (with the model's own split, `vec.build_tokenizer()`)? Is this proportion higher for the misclassified sentences than for the correctly classified ones? What do you conclude about the explanation "the errors come from the unknown words"?

### Exercise 2.5 ⭐⭐ — Attention with two tokens (section 2.2.2)

Two tokens $x_1=(1,0)$, $x_2=(0,1)$; $W_Q=\begin{pmatrix}2&0\\0&1\end{pmatrix}$, $W_K=W_V=I$. Compute by hand the matrix of attention weights $A$ and the output, with $d_k=2$, and check numerically.

### Exercise 2.6 ⭐⭐⭐ — The variance of the scores, and equivariance (sections 2.2.3 and 2.2.4)

1. Prove that if the components of $q$ and $k$ are independent, with mean 0 and variance 1, then $\mathrm{Var}(q\cdot k)=d_k$.
2. Prove that attention without positions is permutation equivariant: if $P$ is a permutation matrix, $\text{Att}(PX)=P\,\text{Att}(X)$.
3. Check the first property by simulation for $d_k=16$.

### Exercise 2.7 ⭐⭐ — Counting the parameters (section 2.2.5)

A transformer has 12 blocks of dimension $d=768$ (per-token network of width $4d$) and a vocabulary of 30,000 tokens. Estimate the number of parameters of the blocks (formula $12d^2+13d$ per block) and of the input embeddings. What share of the total do the embeddings represent?

### Exercise 2.8 ⭐⭐ — The price of length (section 2.2.6)

A model has 32 heads and 40 layers. If we stored the **whole** attention matrix in 16-bit floats (2 bytes) for a text of $n$ tokens, how much memory would it take for $n=2{,}048$ and for $n=32{,}768$? By what factor is the memory multiplied when $n$ is multiplied by 16? Why do modern implementations avoid storing this matrix?

### Exercise 2.9 ⭐ — Temperature (section 2.3.4)

Scores $z=(2,\,1,\,0)$. Compute the softmax probabilities for $T=1$, $T=0.5$ and $T=2$. What are the limits as $T\to0$ and $T\to\infty$? What happens to the entropy?

### Exercise 2.10 ⭐⭐ — Top-k against top-p (section 2.3.4)

Two distributions over ten tokens: (a) $(0.91,\,0.01,\,0.01,\dots)$, where the remaining mass is spread equally over the nine others; (b) uniform (0.1 each). For each one, how many tokens are kept by top-k with $k=5$ and by top-p with $p=0.85$? Which flaw of top-k does this illustrate?

### Exercise 2.11 ⭐⭐ — BPE by hand (section 2.3.2)

Corpus (word: frequency): "sap" 5, "sappy" 2, "happy" 6, "happily" 3. Starting from the characters with an end-of-word mark, carry out by hand the **first three** merges of BPE (in a tie, keep the first pair met in the order of the corpus) and give the split of "happy". Check with the code of application 2.6.

### Exercise 2.12 ⭐⭐ — Evaluating a search (section 2.4.2)

A query has 4 relevant documents (out of 1,000). The engine returns, in this order, documents whose relevance is: 1, 0, 1, 0, 0, 1, 0, 0, 0, 1. Compute the precision at 3, at 5 and at 10, the recall at 5, and the **reciprocal rank** (the inverse of the rank of the first relevant one). What are the limits of an average precision at 5 over fifteen queries?

### Exercise 2.13 ⭐⭐ — The exploding vocabulary (section 2.4.4)

Measure, on the reviews, the **growth of the vocabulary**: the number of distinct words as a function of the number of reviews read (100, 500, 2,000, 8,000), with the surface forms, then after lowercasing, and after stemming with an axe. What do you observe on this corpus? Why would a language that attaches articles and pronouns to words see its curve rise faster?

### Exercise 2.14 ⭐⭐ — Evaluating a RAG (section 2.5.3)

A RAG answers 100 questions: the retrieval puts the right passage at rank 1 for 70 questions and at rank 2 or 3 for 15; for the other 15, it is not in the first three. When the right passage is in the prompt, the model answers correctly in 90% of the cases; when it is not, in 10% of the cases (by luck or general knowledge). What is the share of correct answers if we provide **one** passage (rank 1)? If we provide **three**? Give two reasons not to provide all the available passages.

## Solutions

### Solution 2.1

1. "not" appears in about 49% of the negative reviews against 28% of the positive ones (see the calculation below).
2. Removing "not" changes **practically nothing** in the accuracy on this corpus (0.943 with, 0.944 without: one review out of 1,692): other clues remain in each review. This does not make the removal harmless elsewhere.
3. "Not" reverses the meaning of the neighboring words: without it, "not satisfied" and "satisfied" become identical.

```python
neg = tr[tr["y"] == 0]["text"].apply(lambda s: "not" in tools.tokenize(s)).mean()
pos = tr[tr["y"] == 1]["text"].apply(lambda s: "not" in tools.tokenize(s)).mean()
def accuracy(remove):
    f = (lambda s: " ".join(w for w in tools.tokenize(s) if w != "not")) if remove else (lambda s: s)
    v = TfidfVectorizer(min_df=2).fit(tr["text"].map(f))
    m = LogisticRegression(max_iter=3000, C=3).fit(v.transform(tr["text"].map(f)), tr["y"])
    return m.score(v.transform(te["text"].map(f)), te["y"])
print(f'"not" in {neg:.1%} of the negative reviews and {pos:.1%} of the positive ones | accuracy with: {accuracy(False):.3f}, without: {accuracy(True):.3f}')
```
<!--output-->
```text
"not" in 49.3% of the negative reviews and 28.1% of the positive ones | accuracy with: 0.943, without: 0.944
```

### Solution 2.2

"parcels" and "parcel" are rightly grouped ("parcel"). "reasonably" becomes "reasonab" while "reasonable" stays "reasonable": they should be grouped, and are not. "deliveries" becomes "deliveri" while "delivery" stays "delivery": not grouped either. Stemming with an axe is **simple and imperfect**: it groups the regular plurals well and misses the words whose spelling changes at the end ("-y" and "-ies", "-le" and "-ly").

```python
def stem(word):
    for suf in ("ment", "ly", "es", "s"):
        if word.endswith(suf) and len(word) - len(suf) >= 4:
            return word[: -len(suf)]
    return word
for m in ["parcels", "parcel", "reasonably", "reasonable", "deliveries", "delivery"]:
    print(f"{m:11s} -> {stem(m)}")
```
<!--output-->
```text
parcels     -> parcel
parcel      -> parcel
reasonably  -> reasonab
reasonable  -> reasonable
deliveries  -> deliveri
delivery    -> delivery
```

### Solution 2.3

With $N=3$: "alpha" is in all 3 documents, "beta" in only one. Textbook version: $\text{idf}(\text{alpha})=\ln1=0$, $\text{idf}(\text{beta})=\ln3\approx1.099$. Smoothed version: $\text{idf}(\text{alpha})=\ln\frac44+1=1$, $\text{idf}(\text{beta})=\ln\frac42+1\approx1.693$. The smoothed formula guarantees that a word present everywhere keeps a **strictly positive weight** (1), instead of being erased (0).

```python
tv = TfidfVectorizer(norm=None).fit(["alpha beta", "alpha gamma", "alpha delta"])
print(dict(zip(tv.get_feature_names_out(), tv.idf_.round(3))), "| by hand:", round(math.log(4 / 2) + 1, 3), round(math.log(3), 3))
```
<!--output-->
```text
{'alpha': np.float64(1.0), 'beta': np.float64(1.693), 'delta': np.float64(1.693), 'gamma': np.float64(1.693)} | by hand: 1.693 1.099
```

### Solution 2.4

Over all the sentences, 39% of the words are unknown, and this share is **similar** for the correctly and incorrectly classified sentences (about 40% in both cases, a little less for the wrong ones). The hypothesis "the errors come from the unknown words" therefore does not hold as it stands: the correctly classified sentences also contain many unknown words; a sentence is classified correctly when the few known words carry the right sign, and incorrectly when they are ambiguous. A hypothesis must be **tested**, not assumed.

```python
known = set(vec.vocabulary_)
p = model.predict_proba(vec.transform(tools.PROBES))[:, 1]
correct = (p > 0.5) == tools.Y_PROBES
split_words = vec.build_tokenizer()
unk = np.array([np.mean([w not in known for w in split_words(s.lower())]) for s in tools.PROBES])
overall = np.mean([w not in known for s in tools.PROBES for w in split_words(s.lower())])
print("share of unknown words: overall", overall.round(3), "| correct sentences", unk[correct].mean().round(3), "| wrong sentences", unk[~correct].mean().round(3))
```
<!--output-->
```text
share of unknown words: overall 0.39 | correct sentences 0.43 | wrong sentences 0.39
```

### Solution 2.5

The raw scores $Q K^\top$: $q_1=(2,0)$, $q_2=(0,1)$, $k_1=(1,0)$, $k_2=(0,1)$ give $\begin{pmatrix}2&0\\0&1\end{pmatrix}$; divided by $\sqrt2$: $\begin{pmatrix}1.414&0\\0&0.707\end{pmatrix}$. The softmax, row by row, gives $A_{1\cdot}=(0.804,\;0.196)$ and $A_{2\cdot}=(0.330,\;0.670)$; the output (with $V=X$) is therefore $\begin{pmatrix}0.804&0.196\\0.330&0.670\end{pmatrix}$ (the matrix $A$ itself, because $V=I$).

```python
X = np.array([[1., 0.], [0., 1.]]); Wq = np.diag([2., 1.])
S = (X @ Wq) @ X.T / np.sqrt(2)
A = np.exp(S) / np.exp(S).sum(axis=1, keepdims=True)
print(A.round(3)); print((A @ X).round(3))
```
<!--output-->
```text
[[0.804 0.196]
 [0.33  0.67 ]]
[[0.804 0.196]
 [0.33  0.67 ]]
```

### Solution 2.6

1. $q\cdot k=\sum_mq_mk_m$. The terms $q_mk_m$ are independent, with mean $E[q_m]E[k_m]=0$ and variance $E[q_m^2k_m^2]=E[q_m^2]E[k_m^2]=1$ (independence of $q_m$ and $k_m$). The variance of a sum of independent terms is the sum of the variances: $\mathrm{Var}(q\cdot k)=d_k$.
2. For $X'=PX$: $Q'=PXW_Q=PQ$, and likewise $K'=PK$, $V'=PV$. Then $Q'K'^\top=PQK^\top P^\top$. The row-by-row softmax commutes with the permutation of the rows **and** of the columns (it normalizes each row, over a set of columns that $P^\top$ merely reorders): $\text{softmax}(PSP^\top)=P\,\text{softmax}(S)P^\top$. So $A'V'=PAP^\top\,PV=PAV$ because $P^\top P=I$: the output is permuted like the input.
3. See the code.

```python
rng = np.random.default_rng(0)
q = rng.standard_normal((200000, 16)); k = rng.standard_normal((200000, 16))
print("variance of q·k:", round(float((q * k).sum(axis=1).var()), 2), "(theory: 16)")
```
<!--output-->
```text
variance of q·k: 15.96 (theory: 16)
```

### Solution 2.7

Per block: $12\times768^2+13\times768=7{,}077{,}888+9{,}984=7{,}087{,}872$; for 12 blocks: about 85.1 M. The input embeddings: $30{,}000\times768=23.04$ M. Total ≈ 108 M, of which the embeddings make up about **21%**.

```python
d, L, V = 768, 12, 30000
blocks = L * (12 * d**2 + 13 * d); emb = V * d
print(f"blocks: {blocks / 1e6:.1f} M | embeddings: {emb / 1e6:.2f} M | share of the embeddings: {emb / (blocks + emb):.1%}")
```
<!--output-->
```text
blocks: 85.1 M | embeddings: 23.04 M | share of the embeddings: 21.3%
```

### Solution 2.8

The whole matrix costs $n^2\times2$ bytes, per head and per layer, so $n^2\times2\times32\times40$ bytes. For $n=2{,}048$: about 10.7 GB; for $n=32{,}768$: about **2.7 TB**. The memory is multiplied by $16^2=256$. Modern implementations compute attention **block by block**, without ever writing the whole matrix in fast memory (and recompute what backpropagation needs).

```python
for n in (2048, 32768):
    print(f"n = {n:6d}: {n * n * 2 * 32 * 40 / 1e9:10.1f} GB")
```
<!--output-->
```text
n =   2048:       10.7 GB
n =  32768:     2748.8 GB
```

### Solution 2.9

The softmax of $(2,1,0)$: $e^2=7.389$, $e^1=2.718$, $e^0=1$, sum 11.107: $T=1$ gives $(0.665,\;0.245,\;0.090)$. At $T=0.5$ ($z/T=(4,2,0)$): $(0.867,\;0.117,\;0.016)$; at $T=2$ ($(1,\,0.5,\,0)$): $(0.506,\;0.307,\;0.186)$. Limits: $T\to0$ gives the distribution (1, 0, 0) (greedy decoding, entropy 0); $T\to\infty$ gives $(\frac13,\frac13,\frac13)$ (maximum entropy $\log_23\approx1.585$ bits).

```python
z = np.array([2., 1., 0.])
for T in (0.01, 0.5, 1, 2, 100):
    pT = tools.softmax(z / T)
    print(f"T={T:<5} p={pT.round(3)}  entropy={tools.entropy(pT):.3f} bits")
```
<!--output-->
```text
T=0.01  p=[1. 0. 0.]  entropy=0.000 bits
T=0.5   p=[0.867 0.117 0.016]  entropy=0.636 bits
T=1     p=[0.665 0.245 0.09 ]  entropy=1.201 bits
T=2     p=[0.506 0.307 0.186]  entropy=1.472 bits
T=100   p=[0.337 0.333 0.33 ]  entropy=1.585 bits
```

### Solution 2.10

(a) A concentrated distribution: top-p 0.85 keeps **only one token** (0.91 ≥ 0.85), whereas top-k with $k=5$ keeps 5, four of them almost zero. (b) A flat distribution: top-p 0.85 keeps **9 tokens** (9 × 0.1 = 0.9 ≥ 0.85), while top-k with $k=5$ keeps only 5 and **arbitrarily eliminates** tokens as probable as those it keeps. Top-k ignores the **shape** of the distribution; top-p adapts to it.

```python
pa = np.array([0.91] + [0.09 / 9] * 9); pb = np.full(10, 0.1)
for name, p_ in (("(a) concentrated", pa), ("(b) flat", pb)):
    print(name, "| top-k=5:", int((tools.decoding_probs(np.log(p_), top_k=5) > 0).sum()), "token(s) | top-p=0.85:", int((tools.decoding_probs(np.log(p_), top_p=0.85) > 0).sum()), "token(s)")
```
<!--output-->
```text
(a) concentrated | top-k=5: 5 token(s) | top-p=0.85: 1 token(s)
(b) flat | top-k=5: 5 token(s) | top-p=0.85: 9 token(s)
```

### Solution 2.11

Words (with their end): s a p · (5), s a p p y · (2), h a p p y · (6), h a p p i l y · (3). Pairs: (a,p) = 5+2+6+3 = 16, (p,p) = 2+6+3 = 11, (y,·) = 2+6+3 = 11, (h,a) = 9, (p,y) = 8, (s,a) = 7. **Merge 1**: (a, p), the most frequent (16), gives "ap". After this merge: (ap, p) = 11, (y, ·) = 11, (h, ap) = 9, (p, y) = 8. There is a tie between (ap, p) and (y, ·); (ap, p) is met first (in "sappy"), hence **merge 2**: "app". After it, (y, ·) = 11 is still the most frequent (ahead of (h, app) = 9 and (app, y) = 8): **merge 3**: "y·". Split of "happy": "h", "app", "y·".

```python
f = learn_bpe({"sap": 5, "sappy": 2, "happy": 6, "happily": 3}, 3)
print(f, "| happy ->", split_word("happy", f))
```
<!--output-->
```text
[('a', 'p'), ('ap', 'p'), ('y', '·')] | happy -> ('h', 'app', 'y·')
```

### Solution 2.12

Relevance: 1, 0, 1, 0, 0, 1, 0, 0, 0, 1. Precision at 3 = 2/3 ≈ 0.667; at 5 = 2/5 = 0.4; at 10 = 4/10 = 0.4. Recall at 5 = 2/4 = 0.5. Reciprocal rank = 1/1 = 1. An average precision at 5 over 15 queries is **very noisy** (a single result shifts a query by 0.2, that is, the average by 0.013), depends on the quality of the relevance judgments, ignores the order within the first five and says nothing about recall.

```python
rel = np.array([1, 0, 1, 0, 0, 1, 0, 0, 0, 1])
print({k: round(rel[:k].mean(), 3) for k in (3, 5, 10)}, "| recall@5:", rel[:5].sum() / 4, "| reciprocal rank:", 1 / (1 + int(np.argmax(rel))))
```
<!--output-->
```text
{3: np.float64(0.667), 5: np.float64(0.4), 10: np.float64(0.4)} | recall@5: 0.5 | reciprocal rank: 1.0
```

### Solution 2.13

The vocabulary grows **more slowly** than the number of reviews (216 forms at 100 reviews, 708 at 8,000: Heaps' law). On this corpus of templates, lowercasing mostly brings together the words that open a sentence and their usual form (708 → 653), and stemming reduces almost nothing more (653 → 646); on a real corpus, the gap would be much larger. In a language that attaches articles, conjunctions and pronouns to words, each base word appears in many rare surface forms: the **curve rises faster and does not level off**, hence a larger vocabulary, more unknown words, and the need to normalize or to switch to subwords.

```python
import re
forms = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?|[!?]")            # same split as tools.tokenize, but keeping the capitals
rng = np.random.default_rng(0)
order = rng.permutation(len(reviews))
def growth(f):
    out = {}
    for n in (100, 500, 2000, 8000):
        out[n] = len({f(w) for i in order[:n] for w in forms.findall(reviews["text"].iloc[i])})
    return out
print(pd.DataFrame({"surface forms": growth(lambda w: w), "lowercase": growth(lambda w: w.lower()), "stemming": growth(lambda w: stem(w.lower()))}).to_string())
```
<!--output-->
```text
      surface forms  lowercase  stemming
100             216        194       193
500             322        286       281
2000            439        396       390
8000            708        653       646
```

### Solution 2.14

With **one** passage: $0.70\times0.9+0.30\times0.1=0.63+0.03=0.66$. With **three**: the right passage is in the prompt in $70+15=85$ cases: $0.85\times0.9+0.15\times0.1=0.765+0.015=0.78$. Providing too many passages is bad for two reasons: the **cost and the latency** increase with the length of the prompt (and the context window is limited), and irrelevant passages **distract** the model and increase the risk of a wrong answer (a hypothesis that we test by measuring the share of correct answers as a function of $k$).

```python
p1 = 0.70 * 0.9 + 0.30 * 0.1; p3 = 0.85 * 0.9 + 0.15 * 0.1
print("one passage:", round(p1, 3), "| three passages:", round(p3, 3))
```
<!--output-->
```text
one passage: 0.66 | three passages: 0.78
```


---

# Chapter 3: Big Data and Distributed Computing — exercises and applications

> 🧭 This workbook chapter goes with chapter 3 of the book. The **applications** go through the studies of the book again, step by step and with the code (MapReduce, Amdahl's law, Spark plans, skew, message log, windows and watermark); the **exercises** are worked out by hand first, then checked by computation. Data: a simulated history of **one million transactions** from the shop (function `large_volume` of `build/shop_data4.py`, written to a temporary folder) and the 8,000 customer reviews (`data/reviews.csv`). Prerequisites: chapter 3 of the book; Python with pandas, PySpark and DuckDB (and a recent Java, which Spark needs).

## Applications

### Setup

To be run once. It imports the tools, generates the million transactions in a temporary folder (deleted at the end of the chapter) and starts Spark in local mode. Allow about fifteen seconds for Spark to start.

```python
import os, re, sys, shutil, tempfile, time, zlib, collections, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from pyspark.sql import SparkSession, functions as F, Window

sys.path.insert(0, "build")
import shop_data4

TMP = tempfile.mkdtemp(prefix="v4c3workbook_")
FOLDER = shop_data4.large_volume(1_000_000, 4, folder=os.path.join(TMP, "large"))
spark = (SparkSession.builder.master("local[2]").appName("workbook3")
         .config("spark.ui.enabled", "false").config("spark.sql.shuffle.partitions", "4")
         .config("spark.sql.adaptive.enabled", "false")
         .config("spark.sql.warehouse.dir", TMP + "/warehouse").getOrCreate())
spark.sparkContext.setLogLevel("ERROR")
sales = spark.read.parquet(FOLDER)
print("files:", len(os.listdir(FOLDER)), "; rows:", sales.count(), "; partitions:", sales.rdd.getNumPartitions())

def plan(df):                                        # physical plan, without internal identifiers or paths
    t = df._jdf.queryExecution().executedPlan().toString()
    t = re.sub(r"#\d+L?", "", t)
    t = re.sub(r", \[plan_id=\d+\]", "", t)
    t = re.sub(r"(Location|Batched|ReadSchema|PushedFilters|PartitionFilters|DataFilters|Format|InputPaths)[^\n]*", "", t)
    return "\n".join(l.rstrip() for l in t.splitlines() if l.strip())
```
<!--output-->
```text
files: 4 ; rows: 1000000 ; partitions: 2
```

### Application 3.1 — A complete MapReduce on the reviews (section 3.1.4)

**Context.** The owner wants the **average rating per product category** over the 8,000 reviews. **Goal.** Write the three phases (map, shuffle, reduce) by hand, with a combiner, and measure what the combiner spares the network.

**Step 1: cut into partitions and apply the map function.** Four partitions, like four machines; each machine emits pairs (category, (rating, 1)).

```python
reviews = pd.read_csv("data/reviews.csv")
rows = list(zip(reviews["category"], reviews["rating"]))
partitions = [rows[i::4] for i in range(4)]

def map_partition(rows):
    return [(cat, (rating, 1)) for cat, rating in rows]

pairs = [map_partition(p) for p in partitions]
print("partitions:", [len(p) for p in pairs], "; pairs emitted in total:", sum(len(p) for p in pairs))
```
<!--output-->
```text
partitions: [2000, 2000, 2000, 2000] ; pairs emitted in total: 8000
```

**Step 2: the combiner.** Before the shuffle, each machine adds up locally its pairs of the same category.

```python
def combine(pairs):
    local = {}
    for cat, (s, n) in pairs:
        a, b = local.get(cat, (0, 0))
        local[cat] = (a + s, b + n)
    return list(local.items())

combined = [combine(p) for p in pairs]
print("pairs to shuffle without a combiner:", sum(len(p) for p in pairs))
print("pairs to shuffle with a combiner:", sum(len(p) for p in combined))
```
<!--output-->
```text
pairs to shuffle without a combiner: 8000
pairs to shuffle with a combiner: 16
```

**Step 3: the shuffle.** We send each pair to machine `hash(category) mod 3` (three *reduce* machines). We use `zlib.crc32`, a **stable** hash (Python's own `hash` changes from one run to the next for strings).

```python
reducers = [collections.defaultdict(list) for _ in range(3)]
for p in combined:
    for cat, value in p:
        reducers[zlib.crc32(cat.encode()) % 3][cat].append(value)
for i, r in enumerate(reducers):
    print("reduce machine", i, ":", sorted(r))
```
<!--output-->
```text
reduce machine 0 : []
reduce machine 1 : ['B']
reduce machine 2 : ['A', 'C', 'D']
```

**Step 4: reduce, then check.**

```python
means = {}
for r in reducers:
    for cat, values in r.items():
        means[cat] = sum(s for s, _ in values) / sum(n for _, n in values)
mr = pd.Series(means).sort_index().round(3)
ref = reviews.groupby("category")["rating"].mean().sort_index().round(3)
print(mr.to_string())
print("identical to pandas:", bool(np.allclose(mr, ref)))
```
<!--output-->
```text
A    3.828
B    3.841
C    3.871
D    3.838
identical to pandas: True
```

**Key takeaways.** The result is **exactly** that of pandas, and the combiner reduced the number of pairs that travel. It works because the sum and the count are **associative**. For a **mean**, we cannot combine means (the mean of the means is wrong if the pieces do not have the same size): we combine **(sum, count) pairs**, and divide at the end.

### Application 3.2 — Amdahl's law on your machine (section 3.1.5)

**Context.** We want to know **what share of our computation can be parallelized**, and predict the gain from additional machines. **Goal.** Measure durations with 1, 2 and 4 processes, deduce $p$ from them, then extrapolate.

**Step 1: measure on your computer.** This block is not run here: the durations depend on the machine. Run it on yours (in a Python file, because `multiprocessing` requires the functions to be defined in a file).

```python
import time
from multiprocessing import Pool

def work(n):                                      # a computation that keeps the processor busy
    return sum(i * i % 7 for i in range(n))

if __name__ == "__main__":
    pieces = [3_000_000] * 8
    for k in (1, 2, 4):
        t0 = time.perf_counter()
        with Pool(k) as pool:
            pool.map(work, pieces)
        print(k, "processes:", round(time.perf_counter() - t0, 2), "s")
```

**Step 2: estimate $p$ from durations.** Suppose you measured 120 s with 1 process, 70 s with 2 and 45 s with 4. From $S(n)=T(1)/T(n)=1/[(1-p)+p/n]$ we get $p=\dfrac{1-1/S(n)}{1-1/n}$.

```python
T = {1: 120.0, 2: 70.0, 4: 45.0}
for n in (2, 4):
    S = T[1] / T[n]
    p = (1 - 1 / S) / (1 - 1 / n)
    print(f"n = {n}: speedup {S:.2f}; parallel fraction p = {p:.3f}")
```
<!--output-->
```text
n = 2: speedup 1.71; parallel fraction p = 0.833
n = 4: speedup 2.67; parallel fraction p = 0.833
```

**Step 3: predict.** With the estimated $p$ (it is the same for $n=2$ and $n=4$, which supports the model), what would 8, 16 and 64 machines give? And what is the ceiling?

```python
p = 5 / 6
for n in (8, 16, 64):
    print(f"n = {n:2d}: predicted speedup {1 / ((1 - p) + p / n):.2f}")
print("ceiling:", round(1 / (1 - p), 2))
```
<!--output-->
```text
n =  8: predicted speedup 3.69
n = 16: predicted speedup 4.57
n = 64: predicted speedup 5.57
ceiling: 6.0
```

**Key takeaways.** A $p$ that is **consistent** across several values of $n$ supports the model; if it decreases when $n$ increases, **communication** is weighing in (Amdahl's law is then optimistic). Here, going from 16 to 64 machines gains almost nothing: the ceiling is 6.

### Application 3.3 — Reading execution plans and choosing a join (sections 3.2.4 and 3.2.7)

**Context.** A computation is slow; before touching the code, we read its plan. **Goal.** Count the shuffles (`Exchange`) of four queries and draw a rule from them.

**Step 1: a shuffle counter.**

```python
def shuffles(df):
    t = plan(df)
    return t.count("Exchange hashpartitioning") + t.count("Exchange rangepartitioning") + t.count("Exchange SinglePartition")

q1 = sales.filter(F.col("amount") > 10).select("channel", "amount")
q2 = sales.groupBy("channel").agg(F.sum("amount"))
q3 = sales.groupBy("channel").agg(F.sum("amount").alias("revenue")).orderBy("revenue")
q4 = sales.groupBy("store", "channel").agg(F.sum("amount").alias("s")).groupBy("channel").agg(F.sum("s"))
for name, q in [("filter + projection", q1), ("groupBy", q2), ("groupBy + orderBy", q3), ("two groupBy", q4)]:
    print(f"{name:22s}: {shuffles(q)} shuffle(s)")
```
<!--output-->
```text
filter + projection   : 0 shuffle(s)
groupBy               : 1 shuffle(s)
groupBy + orderBy     : 2 shuffle(s)
two groupBy           : 2 shuffle(s)
```

**Step 2: the joins.** We join the transactions to a catalog of 500 products, with and without a broadcast.

```python
catalog = spark.createDataFrame(pd.DataFrame({"product_id": np.arange(1, 501, dtype=np.int32),
                                              "category": np.array(["Cooking", "Home", "Garden", "Hobbies"])[np.arange(500) % 4]}))
with_bc = sales.join(F.broadcast(catalog), "product_id").groupBy("category").agg(F.sum("amount"))
spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "-1")
without_bc = sales.join(catalog, "product_id").groupBy("category").agg(F.sum("amount"))
print("with broadcast:", shuffles(with_bc), "shuffle(s);", "BroadcastHashJoin" in plan(with_bc))
print("without broadcast:", shuffles(without_bc), "shuffle(s);", "SortMergeJoin" in plan(without_bc))
spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "10485760")
```
<!--output-->
```text
with broadcast: 1 shuffle(s); True
without broadcast: 3 shuffle(s); True
```

**Step 3: the same result?** The two strategies must give the same totals.

```python
a = with_bc.orderBy("category").toPandas()
b = without_bc.orderBy("category").toPandas()
print("same totals per category:", bool(np.allclose(a.iloc[:, 1], b.iloc[:, 1])))
```
<!--output-->
```text
same totals per category: True
```

**Key takeaways.** A filter or a projection **does not shuffle**; a `groupBy` or an `orderBy` shuffles once each; a join without a broadcast adds two. The broadcast changes the **cost** of a join, never its **result**.

### Application 3.4 — Key skew and salting (section 3.2.9)

**Context.** A reseller (customer number 1) accounts for 30% of the transactions. **Goal.** Measure the imbalance, correct it with salting, and check that the final aggregation is unchanged.

**Step 1: create the skew and measure it.**

```python
skewed = sales.withColumn("key", F.when(F.rand(7) < 0.3, F.lit(1)).otherwise(F.col("customer_id")))

def per_partition(df):
    t = df.withColumn("p", F.spark_partition_id()).groupBy("p").count().orderBy("p").toPandas()
    return t["count"].to_numpy()

before = per_partition(skewed.repartition(4, "key"))
print("rows per partition:", before.tolist(), "; largest / mean:", round(before.max() / before.mean(), 2))
```
<!--output-->
```text
rows per partition: [174612, 475813, 174050, 175525] ; largest / mean: 1.9
```

**Step 2: add salt.** We add a grain of salt between 0 and 31 and distribute by the pair (key, salt).

```python
salt = F.floor(F.rand(8) * 32).cast("int")
salted = skewed.withColumn("salt", salt)
after = per_partition(salted.repartition(4, "key", "salt"))
print("rows per partition:", after.tolist(), "; largest / mean:", round(after.max() / after.mean(), 2))
```
<!--output-->
```text
rows per partition: [287706, 259473, 221620, 231201] ; largest / mean: 1.15
```

**Step 3: aggregate in two steps.** We first sum by (key, salt), then aggregate again by key. The result must be identical to the direct aggregation.

```python
direct = skewed.groupBy("key").agg(F.round(F.sum("amount"), 2).alias("revenue"))
two_steps = (salted.groupBy("key", "salt").agg(F.sum("amount").alias("s"))
             .groupBy("key").agg(F.round(F.sum("s"), 2).alias("revenue")))
d = direct.orderBy("key").toPandas()
e = two_steps.orderBy("key").toPandas()
print("keys:", len(d), "; same totals:", bool(np.allclose(d["revenue"], e["revenue"])))
print("share of key 1 in the revenue:", round(float(d.loc[d["key"] == 1, "revenue"].iloc[0] / d["revenue"].sum()), 3))
```
<!--output-->
```text
keys: 194037 ; same totals: True
share of key 1 in the revenue: 0.301
```

**Key takeaways.** Salting spreads the load; the two-step aggregation gives the **same result** because the sum is associative. It makes sense only for operations that we know how to **recombine**; it is useless, or even harmful, if no key dominates.

### Application 3.5 — A message log and an idempotent consumer (section 3.3.3)

**Context.** The sales arrive in a Kafka-style log. **Goal.** Share the partitions between two consumers, suffer a crash, and still obtain correct totals.

**Step 1: the log and the messages.** Each sale carries a unique identifier, and the key is the store.

```python
class Log:
    def __init__(self, partitions):
        self.partitions = [[] for _ in range(partitions)]
    def publish(self, key, value):
        p = zlib.crc32(str(key).encode()) % len(self.partitions)
        self.partitions[p].append((key, value))
        return p, len(self.partitions[p]) - 1
    def read(self, p, offset, maximum=10_000):
        return self.partitions[p][offset:offset + maximum]

log = Log(4)
sample = sales.select("transaction_id", "store", "amount").orderBy("transaction_id").limit(2000).toPandas()
for ident, store, amount in sample.itertuples(index=False):
    log.publish(store, (int(ident), float(amount)))
print("messages per partition:", [len(p) for p in log.partitions])
```
<!--output-->
```text
messages per partition: [404, 796, 421, 379]
```

**Step 2: two consumers, one group.** Each one reads the partitions whose number has the same parity as its rank. Consumer 0 **crashes** after processing 30 messages of its first partition, **before** recording its offset; when it restarts, it reads again from the last recorded offset (0).

```python
def consume(partitions, crashes_after=None):
    """Returns the messages processed (possibly with duplicates)."""
    processed = []
    for p in partitions:
        read = [(key, ident, amount) for key, (ident, amount) in log.read(p, 0)]
        if crashes_after and p == partitions[0]:
            processed += read[:crashes_after]        # processed, but the offset was not recorded before the crash...
        processed += read                            # ... so on restart everything is read again from the recorded offset (0)
    return processed

c0 = consume([0, 2], crashes_after=30)
c1 = consume([1, 3])
everything = c0 + c1
print("messages processed:", len(everything), "; messages published:", len(sample))
```
<!--output-->
```text
messages processed: 2030 ; messages published: 2000
```

**Step 3: naive, then idempotent.**

```python
expected = sample.groupby("store")["amount"].sum().round(2)
naive = pd.DataFrame(everything, columns=["store", "id", "amount"]).groupby("store")["amount"].sum().round(2)
idem = pd.DataFrame(everything, columns=["store", "id", "amount"]).drop_duplicates("id").groupby("store")["amount"].sum().round(2)
print("naive correct:", bool(np.allclose(naive, expected)), "; idempotent correct:", bool(np.allclose(idem, expected)))
```
<!--output-->
```text
naive correct: False ; idempotent correct: True
```

**Key takeaways.** A crash between the processing and the recording of the offset produces **duplicates** (the "at least once" guarantee). The remedy is a unique identifier and **idempotent** processing. Here, `drop_duplicates("id")` plays this role; in production, we remember the identifiers already seen (in a database, with a retention period) or we write with a key that overwrites instead of adding.

### Application 3.6 — Windows and watermark (sections 3.3.4 and 3.3.5)

**Context.** Events arrive out of order. **Goal.** Count them by tumbling and sliding windows, then measure **what a watermark that is too tight costs**.

**Step 1: the events.** Four hundred events simulated with a fixed seed: event time in seconds, amount, and **arrival delay** (most arrive on time, a few are late by up to two minutes).

```python
rng = np.random.default_rng(3)
n = 400
event_time = np.sort(rng.uniform(0, 1800, n))                  # 30 minutes of activity
delay = np.where(rng.random(n) < 0.1, rng.uniform(30, 120, n), rng.uniform(0, 5, n))
amount = rng.gamma(2.0, 20.0, n).round(2)
ev = pd.DataFrame({"time": event_time, "amount": amount, "arrival": event_time + delay}).sort_values("arrival").reset_index(drop=True)
print("events:", len(ev), "; arrived after a more recent event:", int((ev["time"].cummax() > ev["time"]).sum()))
```
<!--output-->
```text
events: 400 ; arrived after a more recent event: 92
```

**Step 2: tumbling and sliding windows (batch computation, exact).**

```python
tumbling = ev.groupby((ev["time"] // 300 * 300).astype(int))["amount"].agg(["count", "sum"]).round(1)
print(tumbling.to_string())
sliding = {d: ev[(ev["time"] >= d) & (ev["time"] < d + 300)]["amount"].sum() for d in range(0, 1800 - 299, 150)}
print("sliding (300 s every 150 s):", {d: round(v) for d, v in sliding.items()})
```
<!--output-->
```text
      count     sum
time               
0        58  2410.4
300      68  2803.3
600      65  2580.9
900      75  2875.7
1200     73  3316.6
1500     61  2259.0
sliding (300 s every 150 s): {0: 2410, 150: 3257, 300: 2803, 450: 2645, 600: 2581, 750: 2399, 900: 2876, 1050: 3571, 1200: 3317, 1350: 2322, 1500: 2259}
```

**Step 3: the watermark.** We process the events in order of **arrival**; a 300 s tumbling window is closed when the watermark (largest event time seen, minus $D$) reaches its end.

```python
def with_watermark(ev, D, width=300):
    latest, dropped, total = 0.0, 0.0, 0.0
    for h, m in zip(ev["time"], ev["amount"]):
        if (h // width) * width + width <= latest - D:
            dropped += m                                       # window already closed: event lost
        else:
            total += m
        latest = max(latest, h)
    return total, dropped

for D in (0, 10, 30, 60, 120):
    kept, lost = with_watermark(ev, D)
    print(f"D = {D:3d} s: amount kept {kept:8.1f}; lost {lost:6.1f} ({lost / ev['amount'].sum():.1%})")
```
<!--output-->
```text
D =   0 s: amount kept  15827.5; lost  418.4 (2.6%)
D =  10 s: amount kept  16097.6; lost  148.4 (0.9%)
D =  30 s: amount kept  16153.4; lost   92.6 (0.6%)
D =  60 s: amount kept  16190.4; lost   55.5 (0.3%)
D = 120 s: amount kept  16246.0; lost    0.0 (0.0%)
```

**Step 4: the cost of the watermark in latency.** A 300 s window can be published only when the watermark reaches its end, that is, **$D$ seconds after** its end at the earliest.

```python
for D in (0, 30, 120):
    print(f"D = {D:3d} s: the result of the window [0, 300) is final only at time {300 + D} s (event time)")
```
<!--output-->
```text
D =   0 s: the result of the window [0, 300) is final only at time 300 s (event time)
D =  30 s: the result of the window [0, 300) is final only at time 330 s (event time)
D = 120 s: the result of the window [0, 300) is final only at time 420 s (event time)
```

**Key takeaways.** The wider the watermark, the less we lose, but the longer we wait: the loss falls to zero once $D$ exceeds the maximum delay (here, 120 s is enough). The right $D$ is chosen by looking at the **distribution of the delays** observed, not by instinct.

## Exercises

### Exercise 3.1 ⭐ — How much memory for which table? (section 3.1.1)

A transaction row takes up about 65 bytes in memory. (a) How much memory would 400 million rows take? Do they fit in a 16 GB computer? (b) We need only the `amount` column (8 bytes per value): what about now?

### Exercise 3.2 ⭐ — Partitioning by hashing (section 3.1.3)

Seven customers have the numbers 12, 25, 33, 40, 58, 61, 77. They are spread over four machines (numbered 0 to 3) by the rule "number modulo 4". (a) Which machine receives each customer? (b) Which machine is the busiest, and by how much does it exceed the mean?

### Exercise 3.3 ⭐⭐ — A combiner by hand (section 3.1.4)

Three machines read the sentences "a b a", "b c" and "a a c" and count the words. (a) Write the pairs emitted by the map phase. (b) How many pairs cross the network without a combiner? With a combiner? (c) Give the final result.

### Exercise 3.4 ⭐ — Applying Amdahl's law (section 3.1.5)

80% of the work of a job can be parallelized. Compute the speedup with 4 and 16 machines, then the ceiling.

### Exercise 3.5 ⭐⭐ — Recovering the parallel fraction (section 3.1.5)

With 8 machines, a job is 4 times faster. (a) What fraction $p$ can be parallelized? (b) What is the ceiling? (c) How many machines are needed for a speedup of 5?

### Exercise 3.6 ⭐⭐ — How many copies? (section 3.1.7)

Each machine fails, independently, with probability $q=0.02$ over some period. (a) What is the probability of losing a block copied on 3 machines? (b) How many copies are needed to go below $10^{-9}$? (c) Out of 1,000 machines, how many fail on average?

### Exercise 3.7 ⭐ — Counting the stages of a plan (section 3.2.4)

Here is a simplified plan (read from bottom to top, as in the book):

```text
Sort revenue DESC
+- Exchange rangepartitioning(revenue)
   +- HashAggregate (final): sum per store
      +- Exchange hashpartitioning(store)
         +- HashAggregate (partial)
            +- Filter (amount > 0)
               +- Scan parquet [store, amount]
```

(a) How many shuffles? (b) Into how many stages does Spark cut this computation? (c) Which operations are narrow?

### Exercise 3.8 ⭐⭐ — Narrow or wide? (section 3.2.4)

Sort into narrow and wide transformations: `select`, `filter`, `withColumn`, `groupBy().agg()`, broadcast join (on the side of the large table), sort-merge join, `distinct`, `orderBy`, `union`, `coalesce`, `repartition`, window function with `partitionBy`.

### Exercise 3.9 ⭐⭐ — How much data travels? (section 3.2.7)

A table of 2 million rows of 65 bytes is joined to a catalog of 500 rows of 20 bytes, on a cluster of 10 executors. Estimate the amount of data sent (a) by the broadcast join, (b) by the sort-merge join (assume that both tables are shuffled in full). (c) What is the ratio?

### Exercise 3.10 ⭐⭐ — Sizing the partitions (section 3.2.6)

We process 50 GB on 5 executors with 4 cores each. (a) How many partitions of 128 MB? (b) How many per core? (c) How many "waves" of tasks are needed to process everything?

### Exercise 3.11 ⭐⭐ — Skew in figures (section 3.2.9)

One million rows are spread over 4 partitions by hashing the key; a single key accounts for 30% of the rows, the others are uniform. (a) How many rows are in the largest partition? What is its ratio to the mean? (b) Same question with 100 partitions. (c) What do you conclude about the effect of adding machines?

### Exercise 3.12 ⭐⭐⭐ — A median cannot be combined (sections 3.1.4 and 3.2)

(a) Two partitions contain $\{1, 2, 3, 100\}$ and $\{4, 5, 6\}$. Compare the exact median with the **mean of the medians** of the partitions. (b) On the amounts of the million transactions, compare the exact median with Spark's approximate median (`percentile_approx`).

### Exercise 3.13 ⭐⭐ — Small files (section 3.2.10)

A DataFrame of 40 partitions is written with `partitionBy("channel")` (3 values). (a) How many files at most? (b) Same question after `coalesce(4)`. (c) If opening a file has a fixed cost of 50 ms, what is the total fixed cost in each case?

### Exercise 3.14 ⭐ — Partitions and offsets of a log (section 3.3.3)

Six messages with keys 7, 8, 9, 10, 13, 16 are published in this order in a topic with three partitions, with the rule "key modulo 3". (a) For each message, give (partition, offset). (b) A consumer reads partition 1 from offset 2: what does it see? (c) What is the flaw of this partitioning?

### Exercise 3.15 ⭐⭐ — Delivery guarantees (section 3.3.3)

A consumer has ten messages to process. It crashes **once**, while processing the sixth, then restarts. How many messages are processed in total (counting repetitions), and how many are missing, depending on whether the offset is recorded (a) **before** the processing or (b) **after** it? Which guarantee does each order provide?

### Exercise 3.16 ⭐⭐ — Tumbling and sliding windows (section 3.3.4)

Events occur at seconds 5, 12, 25, 31, 44 and 58. (a) Count them by tumbling windows of 20 s. (b) Count them by sliding windows of 20 s that move forward by 10 s (starting from the window $[-10, 10)$). (c) Check that the total number of memberships is the number of events multiplied by 2.

### Exercise 3.17 ⭐⭐ — The watermark by hand (section 3.3.5)

Events arrive in the following order, identified by their event time (in seconds): 10, 50, 90, 30, 130, 70, 20. The tumbling windows last 60 s; the tolerated delay is $D=40$ s. (a) Which events are dropped? (b) What minimum value of $D$ would have kept all the events?

### Exercise 3.18 ⭐⭐⭐ — Session windows (section 3.3.4)

A web user's events occur at seconds 4, 10, 15, 40, 44 and 90. A session closes after a silence of at least 20 s. (a) How many sessions are there, and which ones? (b) How long does each one last (from the first to the last event)? (c) Write a function that computes this for any list of times.

## Solutions

### Solution 3.1

(a) $400\times10^6\times65=26\times10^9$ bytes, or **26 GB**: **no**, this does not fit in 16 GB. (b) With the `amount` column alone: $400\times10^6\times8=3.2$ GB, which fit easily. **Lesson**: reading only the useful columns (columnar storage, section 3.1.9) can be enough to avoid distributing.

```python
print("all the columns:", 400e6 * 65 / 1e9, "GB; amount column alone:", 400e6 * 8 / 1e9, "GB")
```
<!--output-->
```text
all the columns: 26.0 GB; amount column alone: 3.2 GB
```

### Solution 3.2

(a) $12\bmod4=0$, $25\bmod4=1$, $33\bmod4=1$, $40\bmod4=0$, $58\bmod4=2$, $61\bmod4=1$, $77\bmod4=1$. (b) Machine 1 receives customers 25, 33, 61 and 77, that is, **4 out of 7**. The mean is $7/4=1.75$; the ratio is $4/1.75\approx2.29$: machine 1 has **2.3 times the mean load**. With so few keys, chance alone is enough to create an imbalance.

```python
customers = [12, 25, 33, 40, 58, 61, 77]
load = collections.Counter(c % 4 for c in customers)
print(dict(sorted(load.items())), "; largest / mean:", round(max(load.values()) / (len(customers) / 4), 2))
```
<!--output-->
```text
{0: 2, 1: 4, 2: 1} ; largest / mean: 2.29
```

### Solution 3.3

(a) Map: machine 1: (a,1) (b,1) (a,1); machine 2: (b,1) (c,1); machine 3: (a,1) (a,1) (c,1). (b) **Without a combiner**, all 8 pairs cross the network. **With a combiner**: machine 1 sends (a,2) (b,1); machine 2: (b,1) (c,1); machine 3: (a,2) (c,1): **6 pairs**, or 25% fewer. (c) Reduce: $a=2+2=4$, $b=1+1=2$, $c=1+1=2$; a total of 8 words, like the 8 input words.

```python
inputs = ["a b a", "b c", "a a c"]
partial = [collections.Counter(p.split()) for p in inputs]
print("pairs without a combiner:", sum(len(p.split()) for p in inputs), "; with a combiner:", sum(len(c) for c in partial))
print("result:", dict(sum(partial, collections.Counter())))
```
<!--output-->
```text
pairs without a combiner: 8 ; with a combiner: 6
result: {'a': 4, 'b': 2, 'c': 2}
```

### Solution 3.4

$S(4)=\dfrac{1}{0.2+0.8/4}=\dfrac{1}{0.4}=2.5$; $S(16)=\dfrac{1}{0.2+0.05}=4$; ceiling $=\dfrac1{0.2}=5$. Quadrupling the machines (from 4 to 16) gains only 60%.

```python
amdahl = lambda p, n: 1 / ((1 - p) + p / n)
print(round(amdahl(0.8, 4), 2), round(amdahl(0.8, 16), 2), round(1 / (1 - 0.8), 2))
```
<!--output-->
```text
2.5 4.0 5.0
```

### Solution 3.5

(a) $\dfrac14=(1-p)+\dfrac p8=1-\dfrac{7p}{8}$, so $p=\dfrac{8}{7}\times\dfrac34=\dfrac67\approx0.857$. (b) Ceiling $=\dfrac1{1-p}=7$. (c) For $S=5$: $\dfrac15=\dfrac17+\dfrac{6/7}{n}$, so $\dfrac{6/7}{n}=\dfrac15-\dfrac17=\dfrac2{35}$ and $n=\dfrac67\times\dfrac{35}{2}=15$. **Fifteen machines** to go from 4 to 5: the return is poor.

```python
p = 6 / 7
print(round(p, 3), round(1 / (1 - p), 2), round(amdahl(p, 8), 2), round(amdahl(p, 15), 2))
```
<!--output-->
```text
0.857 7.0 4.0 5.0
```

### Solution 3.6

(a) $q^3=0.02^3=8\times10^{-6}$. (b) We want $0.02^k\le10^{-9}$, that is, $k\ge\dfrac{9}{-\log_{10}0.02}=\dfrac{9}{1.699}\approx5.3$: **6 copies**. (c) $1000\times0.02=20$ failed machines on average: at this scale, **failures are the norm**. The calculation assumes **independent** failures: a power cut in a server rack hits several copies at once, which is why the copies are placed in different locations.

```python
print(f"{0.02 ** 3:.1e}", int(np.ceil(9 / -np.log10(0.02))), 1000 * 0.02)
```
<!--output-->
```text
8.0e-06 6 20.0
```

### Solution 3.7

(a) **Two** shuffles: `Exchange hashpartitioning(store)` for the aggregation, `Exchange rangepartitioning(revenue)` for the sort. (b) **Three stages**: we cut at each `Exchange` (read, filter and partial aggregation; final aggregation; sort). (c) The narrow ones are the `Scan`, the `Filter` and the **partial** aggregation (which works in place); the final aggregation and the sort start only once the shuffle is finished.

### Solution 3.8

**Narrow**: `select`, `filter`, `withColumn`, broadcast join (on the side of the large table: it does not move), `union`, `coalesce` (merges neighboring partitions without a shuffle). **Wide**: `groupBy().agg()`, sort-merge join, `distinct`, `orderBy`, `repartition`, window function with `partitionBy`.

### Solution 3.9

(a) **Broadcast**: the catalog weighs $500\times20$ bytes, or 10 KB; it is sent to each of the 10 executors: $10\times10=100$ KB. (b) **Sort-merge**: the whole large table is shuffled, $2\times10^6\times65$ bytes, or 130 MB, plus 10 KB. (c) The ratio is $130\,\text{MB}/100\,\text{KB}=1{,}300$: the broadcast sends **one thousand three hundred times less** data.

```python
print("broadcast:", 500 * 20 * 10, "bytes; shuffle:", 2_000_000 * 65 + 500 * 20, "bytes; ratio:", round((2_000_000 * 65 + 500 * 20) / (500 * 20 * 10)))
```
<!--output-->
```text
broadcast: 100000 bytes; shuffle: 130010000 bytes; ratio: 1300
```

### Solution 3.10

(a) $50\,\text{GB}=50{,}000\,\text{MB}$; $50{,}000/128\approx390.6$, so **391 partitions**. (b) The cluster has $5\times4=20$ cores: $391/20\approx19.6$ partitions per core. (c) Each core processes one task at a time: we need $\lceil391/20\rceil=\mathbf{20}$ waves. More than four partitions per core is not a flaw: what decides is the **size** of the pieces (small enough to fit in memory, large enough for the overhead to remain negligible).

```python
n = int(np.ceil(50_000 / 128)); print(n, round(n / 20, 1), int(np.ceil(n / 20)))
```
<!--output-->
```text
391 19.6 20
```

### Solution 3.11

(a) The dominant key weighs $300{,}000$ rows; the other $700{,}000$ are spread uniformly: $700{,}000/4=175{,}000$ per partition. The largest has $300{,}000+175{,}000=475{,}000$ rows; the mean is $250{,}000$; the ratio is **1.9**. (b) With 100 partitions: $300{,}000+7{,}000=307{,}000$ for a mean of $10{,}000$: the ratio is **30.7**. (c) **Adding machines makes the imbalance worse**: the partition of the dominant key never falls below 300,000 rows, while the mean keeps decreasing. The duration of the computation remains that of this partition: it is Amdahl's ceiling in its "one overloaded task" version, and the whole point of salting.

```python
for k in (4, 100):
    biggest = 300_000 + 700_000 / k
    print(k, "partitions:", int(biggest), "rows; ratio", round(biggest / (1_000_000 / k), 1))
```
<!--output-->
```text
4 partitions: 475000 rows; ratio 1.9
100 partitions: 307000 rows; ratio 30.7
```

### Solution 3.12

(a) The exact median of $\{1,2,3,4,5,6,100\}$ is **4**. The medians of the partitions are $2.5$ (for $\{1,2,3,100\}$) and $5$; their mean is $3.75$: **wrong**, because the median is **not associative**: it cannot be rebuilt from partial medians. (b) We need another algorithm: each partition is summarized by a **sketch** (a histogram, approximate quantiles), then the summaries are combined. This is what `percentile_approx` does, with a controlled error.

```python
a, b = [1, 2, 3, 100], [4, 5, 6]
print("exact:", np.median(a + b), "; mean of the medians:", (np.median(a) + np.median(b)) / 2)
exact = float(sales.toPandas()["amount"].median())
approx = sales.agg(F.percentile_approx("amount", 0.5, 10000)).first()[0]
print("exact median:", round(exact, 2), "; approximate:", round(approx, 2), "; relative gap < 1%:", abs(approx - exact) / exact < 0.01)
```
<!--output-->
```text
exact: 4.0 ; mean of the medians: 3.75
exact median: 29.98 ; approximate: 29.99 ; relative gap < 1%: True
```

### Solution 3.13

(a) Each of the 40 partitions may contain rows from all three channels: **up to $40\times3=120$ files**. (b) After `coalesce(4)`: **up to $4\times3=12$ files**. (c) $120\times50\,\text{ms}=6\,\text{s}$ versus $12\times50\,\text{ms}=0.6\,\text{s}$: **ten times less** fixed cost, for exactly the same data. With 100,000 files, this cost becomes hours.

### Solution 3.14

(a) $7\bmod3=1$, $8\bmod3=2$, $9\bmod3=0$, $10\bmod3=1$, $13\bmod3=1$, $16\bmod3=1$. In order of arrival: key 7 → (1, 0); key 8 → (2, 0); key 9 → (0, 0); key 10 → (1, 1); key 13 → (1, 2); key 16 → (1, 3). (b) From offset 2 of partition 1, it reads keys **13 and 16**. (c) Partition 1 receives **4 messages out of 6**: it is unbalanced, as in exercise 3.2. Hashing **few distinct keys** balances badly; a good topic has **many more keys than partitions**.

```python
keys = [7, 8, 9, 10, 13, 16]
count = collections.Counter()
for c in keys:
    p = c % 3; print(c, "→", (p, count[p])); count[p] += 1
```
<!--output-->
```text
7 → (1, 0)
8 → (2, 0)
9 → (0, 0)
10 → (1, 1)
13 → (1, 2)
16 → (1, 3)
```

### Solution 3.15

(a) **Offset recorded before**: after the restart, the sixth message is considered read, but its processing was not finished. It is **lost**: 9 messages processed, 1 missing. This is the **at most once** guarantee. (b) **Offset recorded after**: the sixth message, processed but not acknowledged, is **read again**: it was processed twice, which makes 11 processings for 10 messages, 0 missing, 1 duplicate. This is the **at least once** guarantee. To have neither loss nor duplicate (**exactly once**), we record the offset after **idempotent** processing (identifiers), or we group the processing and the recording of the offset in one transaction.

### Solution 3.16

(a) $[0,20)$: 5, 12 → **2**; $[20,40)$: 25, 31 → **2**; $[40,60)$: 44, 58 → **2**. (b) $[-10,10)$: 5 → **1**; $[0,20)$: 5, 12 → **2**; $[10,30)$: 12, 25 → **2**; $[20,40)$: 25, 31 → **2**; $[30,50)$: 31, 44 → **2**; $[40,60)$: 44, 58 → **2**; $[50,70)$: 58 → **1**. (c) $1+2+2+2+2+2+1=12=6\times2$: each event belongs to **two** sliding windows (duration 20 s, step 10 s: duration divided by step).

```python
ev = [5, 12, 25, 31, 44, 58]
windows = {d: [t for t in ev if d <= t < d + 20] for d in range(-10, 60, 10)}
print({d: len(v) for d, v in windows.items()}, "; memberships:", sum(len(v) for v in windows.values()))
```
<!--output-->
```text
{-10: 1, 0: 2, 10: 2, 20: 2, 30: 2, 40: 2, 50: 1} ; memberships: 12
```

### Solution 3.17

At each arrival, we compare the **end of the window** of the event with the watermark, computed from the largest time seen **before** this event ($D=40$).

| Arrival | Largest time seen before | Watermark | Window (end) | Outcome |
|---|---|---|---|---|
| 10 | 0 | −40 | $[0,60)$ (60) | kept |
| 50 | 10 | −30 | $[0,60)$ (60) | kept |
| 90 | 50 | 10 | $[60,120)$ (120) | kept |
| 30 | 90 | 50 | $[0,60)$ (60) | kept: $60>50$ |
| 130 | 90 | 50 | $[120,180)$ (180) | kept |
| 70 | 130 | 90 | $[60,120)$ (120) | kept: $120>90$ |
| 20 | 130 | 90 | $[0,60)$ (60) | **dropped**: $60\le90$ |

(a) **Only event 20** is dropped. (b) When 20 arrived, the watermark would have had to be below 60: $130-D<60$, that is, **$D>70$** (for example $D=71$ s).

```python
def dropped(order, D, width=60):
    latest, out = 0, []
    for h in order:
        if h // width * width + width <= latest - D:
            out.append(h)
        latest = max(latest, h)
    return out

order = [10, 50, 90, 30, 130, 70, 20]
print("D = 40:", dropped(order, 40), "; D = 70:", dropped(order, 70), "; D = 71:", dropped(order, 71))
```
<!--output-->
```text
D = 40: [20] ; D = 70: [20] ; D = 71: []
```

### Solution 3.18

(a) The silences: $10-4=6$, $15-10=5$, $40-15=25$ ($\ge20$: **new session**), $44-40=4$, $90-44=46$ (**new session**). Three sessions: $\{4,10,15\}$, $\{40,44\}$ and $\{90\}$. (b) Durations (first to last event): $15-4=11$ s, $44-40=4$ s, and $0$ s for the session with a single event. (c) The code below sorts the times, then cuts at each silence of at least `silence` seconds.

```python
def sessions(times, silence=20):
    out = []
    for h in sorted(times):
        if out and h - out[-1][-1] < silence:
            out[-1].append(h)
        else:
            out.append([h])
    return out

s = sessions([4, 10, 15, 40, 44, 90])
print(s, "; durations:", [x[-1] - x[0] for x in s])
```
<!--output-->
```text
[[4, 10, 15], [40, 44], [90]] ; durations: [11, 4, 0]
```

### Cleanup

```python
spark.stop()
shutil.rmtree(TMP, ignore_errors=True)
print("temporary folder deleted:", not os.path.exists(TMP))
```
<!--output-->
```text
temporary folder deleted: True
```


---

# Chapter 4: MLOps — exercises and applications

> 🧭 This workbook chapter goes with chapter 4 of the book. The **applications** go back, step by step and with the code, over what the book only summarized (a set of tests, a scoring API, a canary deployment with rollback, a log and late labels, orchestration, experiment tracking, a quality gate, a simulated month of production) and end with a **complete chain** from end to end; the **exercises** are solved at the end. Read it **from top to bottom**: the objects created in the "Setup" section are used everywhere. Everything runs **offline and inside the Python process** (the API is queried by a test client, experiments are tracked in a temporary SQLite database); the examples of Docker, Kubernetes, Airflow or GitHub Actions are not executed (see the book). The data are those of the book: `customers_ml.csv`, the customers of a simulated shop, with 90-day churn, `churn_90d`, as the target.

## Setup

A single cell loads the libraries, the data, the split into three sets (60% training, 20% test, 20% "production pool") and the chapter's two models. The utility functions (`load_data`, `model_v1`, `model_v2`, `psi`, `week`, `create_app`, `MiniOrchestrator`...) are in `build/tools_ch04.py`; their code is the one whose principle the book describes. A temporary folder `WORK` receives every file we create; it is **deleted at the end**. The columns `spend_6m`, `true_segment` and `orders_after_target` are **never** features.

```python
import atexit, hashlib, json, math, os, shutil, sys, tempfile, time, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np
import pandas as pd
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from sklearn.metrics import roc_auc_score
from tools_ch04 import load_data, model_v1, model_v2, hash_file, psi, week, create_app, row_json, MiniOrchestrator

WORK = tempfile.mkdtemp(prefix="wb04_", dir=os.environ.get("TMPDIR"))
atexit.register(shutil.rmtree, WORK, ignore_errors=True)
d = load_data()
v1, v2 = model_v1(d), model_v2(d)
Xtr, Xte, Xpool, ytr, yte = d["Xtr"], d["Xte"], d["Xpool"], d["ytr"], d["yte"].to_numpy()
COLUMNS = list(d["X"].columns)
s1_te, s2_te = v1.predict_proba(Xte)[:, 1], v2.predict_proba(Xte)[:, 1]
print(len(Xtr), "training customers,", len(Xte), "test customers,", len(Xpool), "in the pool; test AUC:",
      round(roc_auc_score(yte, s1_te), 3), "(v1),", round(roc_auc_score(yte, s2_te), 3), "(v2)")
```
<!--output-->
```text
7200 training customers, 2400 test customers, 2400 in the pool; test AUC: 0.867 (v1), 0.893 (v2)
```


## Applications

### Application 4.1 — A set of tests for a batch of data

*Section 4.1 of the book.* **Goal**: write the tests that protect the model, try them on realistic **incidents**, and discover that range tests alone are never enough.

**Step 1: the fingerprint of a training run.** Before testing anything, we record what would let us redo the training: the hash of the data, the configuration, the versions.

```python
import platform, sklearn
fingerprint = {"data": hash_file("data/customers_ml.csv"), "config": {"seed": 0, "test_share": 0.4},
               "python": platform.python_version(), "sklearn": sklearn.__version__, "pandas": pd.__version__}
print(json.dumps(fingerprint))
```
<!--output-->
```text
{"data": "97dda0f4b5f2", "config": {"seed": 0, "test_share": 0.4}, "python": "3.13.3", "sklearn": "1.9.1", "pandas": "3.0.6"}
```

**Step 2: the tests.** A test is a function that returns true or false. We write five of them: the schema, the ranges, the absence of any forbidden column, independence from the order of the rows, and the **stability of the distribution** (the PSI of each numeric feature, relative to the training set, stays below 0.25).

```python
FORBIDDEN = {"churn_90d", "orders_after_target", "true_segment", "spend_6m", "customer_id"}

def check(batch, model):
    res = {"schema": list(batch.columns) == COLUMNS, "no forbidden column": not (FORBIDDEN & set(batch.columns))}
    if not res["schema"]:
        return {**res, "ranges": None, "row order": None, "distribution": None}              # no point in going further
    res["ranges"] = bool(batch["age"].between(18, 100).all() and batch["promo_share"].dropna().between(0, 1).all()
                         and batch["recency_days"].between(0, 365).all())
    p = model.predict_proba(batch)[:, 1]
    m = batch.sample(frac=1, random_state=0)                                                 # same customers, another order
    res["row order"] = bool(np.allclose(pd.Series(model.predict_proba(m)[:, 1], index=m.index).loc[batch.index], p))
    res["distribution"] = bool(max(psi(Xtr[c], batch[c]) for c in d["num"]) < 0.25)
    return res
```

**Step 3: four batches.** One valid batch, then three incidents: the promotion share sent as a percentage, the recency sent **in weeks**, a column that disappears from the export.

```python
batches = {"valid": Xte,
           "promo share in %": Xte.assign(promo_share=Xte["promo_share"] * 100),
           "recency in weeks": Xte.assign(recency_days=Xte["recency_days"] // 7),
           "missing column": Xte.drop(columns=["city"])}
tab = pd.DataFrame({name: check(batch, v2) for name, batch in batches.items()}).T
print(tab.map(lambda v: "—" if v is None else ("yes" if v else "NO")).to_string())
```
<!--output-->
```text
                 schema no forbidden column ranges row order distribution
valid               yes                 yes    yes       yes          yes
promo share in %    yes                 yes     NO       yes           NO
recency in weeks    yes                 yes    yes       yes           NO
missing column       NO                 yes      —         —            —
```

**Reading the result.** The valid batch passes every test. The **promotion share as a percentage** is stopped both by the range test and by the distribution test. The **recency in weeks** is the instructive case: the values (from 0 to 52) stay **inside the allowed range** (from 0 to 365); only the distribution test sees it. As for the missing column, it is stopped at the schema, before any computation.


**Going further.** Add a **non-regression** test (the AUC on the test set must not fall below 0.85) and a **behavior** test: with an identical profile, a customer who returns more products must not have a lower risk under the logistic regression `v1`. Which test would fail if we replaced `v1` with a model trained on shuffled labels?

### Application 4.2 — A scoring API, from the request to the error

*Section 4.2 of the book.* **Goal**: serve `v2` through an API, check parity with the offline prediction, provoke errors, and measure the order of magnitude of the latency.

**Step 1: the service.** We save the model, build the application, and query it with a test client (no network port is opened).

```python
from fastapi.testclient import TestClient
path_v2 = os.path.join(WORK, "churn_v2.joblib"); joblib.dump(v2, path_v2)
api = TestClient(create_app(path_v2, COLUMNS, version="2.0.0"))
customer = row_json(Xte.iloc[0])
print(api.get("/health").json())
r = api.post("/predict", json=customer)
print(r.status_code, r.json(), "| offline:", round(float(v2.predict_proba(Xte.iloc[[0]])[0, 1]), 4))
```
<!--output-->
```text
{'status': 'ok', 'version': '2.0.0'}
200 {'probability': 0.0049, 'version': '2.0.0'} | offline: 0.0049
```

**Step 2: parity on a batch.** We send 100 customers to `/predict_batch` and compare with the probabilities computed directly.

```python
batch = [row_json(Xte.iloc[i]) for i in range(100)]
resp = np.array(api.post("/predict_batch", json=batch).json()["probabilities"])
gap = np.abs(resp - v2.predict_proba(Xte.iloc[:100])[:, 1]).max()
print("largest gap between the API and the model:", round(float(gap), 5))
```
<!--output-->
```text
largest gap between the API and the model: 5e-05
```

The difference comes only from the **rounding to 4 decimals** of the JSON response (the gap cannot exceed $0.5\times10^{-4}$).

**Step 3: provoking errors.** Four invalid requests: an age out of range, a missing field, a wrong type, a fraction outside $[0,1]$. For each one, we print the status code and the field it points to.

```python
attempts = {"age of 17": {**customer, "age": 17}, "missing city": {k: v for k, v in customer.items() if k != "city"},
            "age in words": {**customer, "age": "twenty"}, "promo share of 90": {**customer, "promo_share": 90}}
for name, body in attempts.items():
    e = api.post("/predict", json=body)
    err = e.json()["detail"][0]
    print(f"{name:18s}→ {e.status_code} · field {err['loc'][-1]:12s} · {err['type']}")
```
<!--output-->
```text
age of 17         → 422 · field age          · greater_than_equal
missing city      → 422 · field city         · missing
age in words      → 422 · field age          · int_parsing
promo share of 90 → 422 · field promo_share  · less_than_equal
```

**Step 4: latency.** We time 200 calls in a row. The durations depend on the machine: we do not print their values, only whether the **service objective** (95% of the responses under 500 ms, very generous for this test) is met; the percentile of the latency is computed by `np.percentile`.

```python
durations = []
for i in range(200):
    t0 = time.perf_counter(); api.post("/predict", json=row_json(Xte.iloc[i])); durations.append(time.perf_counter() - t0)
p50, p95 = np.percentile(durations, [50, 95])
print("p95 under 500 ms:", bool(p95 < 0.5), "| p95 larger than the median:", bool(p95 >= p50))
```
<!--output-->
```text
p95 under 500 ms: True | p95 larger than the median: True
```

**Questions.** (a) Why does the response contain only the probability and the version, and not the list of features? (b) What would happen if the model were reloaded **at every request**? (c) A customer is sent with `"device": null`: is the request accepted? Why? *(Answers: (a) to minimize what goes out (security, 4.6); (b) loading costs far more than predicting, which is why the model is loaded once, at startup; (c) yes, `device` is optional in the contract, and the model handles the missing value.)*

### Application 4.3 — A canary deployment with automatic rollback

*Section 4.2 of the book.* **Goal**: simulate a canary week in which the new version has a **defect** in its data preparation, spot the defect with an indicator, and roll back by changing the alias.

**Step 1: routing.** Each customer is sent to the "champion" or the "canary" version by the hash of their identifier; we check that the actual share is close to the announced one.

```python
def in_canary(customer_id, canary_share):
    return int(hashlib.sha256(str(customer_id).encode()).hexdigest(), 16) % 100 < canary_share

def served_version(customer_id, canary_share, alias):
    return alias["canary"] if in_canary(customer_id, canary_share) else alias["champion"]

alias = {"champion": "1.0.0", "canary": "2.0.0"}
served = np.array([served_version(i, 10, alias) for i in range(len(Xpool))])
print("share actually served by the canary:", f"{100 * (served == '2.0.0').mean():.1f}% (announced: 10%)")
```
<!--output-->
```text
share actually served by the canary: 10.4% (announced: 10%)
```

**Step 2: a week of traffic.** Every day, 2,000 customers are drawn (with replacement) from the pool. The champion (`v1`) answers the customers routed to it; the canary (`v2`) answers the others. **From day 4 on**, a bug introduced by the team makes the canary receive the recency **in weeks** (as in 4.1). The indicator we monitor is the gap between the mean score of the canary and that of the champion; the rule: if the gap exceeds 0.03 **two days in a row**, we roll back.

```python
rng = np.random.default_rng(42)
rows, alert_yesterday = [], False
for day in range(1, 8):
    idx = rng.integers(0, len(Xpool), 2000)
    batch = Xpool.iloc[idx]
    is_canary = np.array([in_canary(i, 10) for i in idx])
    canary_model = v2 if alias["canary"] == "2.0.0" else v1                                  # what the alias points to
    batch_c = batch[is_canary]
    if day >= 4 and canary_model is v2:
        batch_c = batch_c.assign(recency_days=batch_c["recency_days"] / 7)                    # the bug of version 2
    m_champ = v1.predict_proba(batch[~is_canary])[:, 1].mean()
    m_can = canary_model.predict_proba(batch_c)[:, 1].mean()
    gap = abs(m_can - m_champ)
    alert = bool(gap > 0.03)
    if alert and alert_yesterday and canary_model is v2:
        alias["canary"] = "1.0.0"                                                           # rollback: we move the alias
    rows.append((day, round(100 * is_canary.mean(), 1), round(m_champ, 3), round(m_can, 3), round(gap, 3), alert, alias["canary"]))
    alert_yesterday = alert
print(pd.DataFrame(rows, columns=["day", "% canary", "champion score", "canary score", "gap", "alert", "canary alias after"]).to_string(index=False))
```
<!--output-->
```text
 day  % canary  champion score  canary score   gap  alert canary alias after
   1       9.8           0.138         0.136 0.002  False              2.0.0
   2       9.4           0.141         0.136 0.005  False              2.0.0
   3      10.8           0.144         0.124 0.020  False              2.0.0
   4       9.9           0.137         0.053 0.083   True              2.0.0
   5      10.1           0.132         0.063 0.069   True              1.0.0
   6       9.6           0.129         0.148 0.019  False              1.0.0
   7      10.8           0.130         0.149 0.020  False              1.0.0
```


**Reading the result.** For the first three days, the gap is of the order of the sampling noise (the canary sees only about 200 customers a day): no alert. On day 4, the bug makes the canary's mean score collapse; a single alert may be noise, **two days in a row** is a signal, and the alias is moved back to version 1 on day 5. On the following days, every customer is served by the champion: the service was never interrupted and **no code was changed**.

**Going further.** (1) Replace the rule "0.03 two days in a row" with "0.02 on a single day": how many false alarms do you get before day 4 over 200 simulated histories? (2) Lower the canary's share to 2%: is the bug still detected, and in how many days? Relate the answer to the calculation of the number of customers needed given in the book.

### Application 4.4 — The prediction log and the late labels

*Section 4.3 of the book.* **Goal**: log sixty days of predictions, measure performance **as the labels arrive**, and compare it with the estimate made without labels.

**Step 1: logging.** Every day, 40 customers from the pool ask for a score. The service writes one JSON line per prediction: identifier, day, version, probability, a few inputs to monitor.

```python
def log_prediction(file, pred_id, day, customer, proba, version):
    line = {"id": pred_id, "day": day, "version": version, "proba": round(proba, 4),
            "inputs": {k: customer[k] for k in ("recency_days", "average_satisfaction", "promo_share")}}
    with open(file, "a") as f:
        f.write(json.dumps(line) + "\n")

log_file = os.path.join(WORK, "log.jsonl")
sp = v2.predict_proba(Xpool)[:, 1]
for i in range(len(Xpool)):
    log_prediction(log_file, i, i // 40, row_json(Xpool.iloc[i]), float(sp[i]), "2.0.0")
log = pd.read_json(log_file, lines=True)
print(len(log), "lines over", log["day"].nunique(), "days; columns:", list(log.columns))
```
<!--output-->
```text
2400 lines over 60 days; columns: ['id', 'day', 'version', 'proba', 'inputs']
```

**Step 2: the labels arrive 90 days later.** We define a function that matches the log with the labels available **on a given observation date** (only predictions at least 90 days old have their label) and returns the AUC with a bootstrap confidence interval.

```python
labels = pd.Series(d["ypool"])
rng = np.random.default_rng(1)

def performance_on_date(obs, rep=300):
    mature = log[log["day"] + 90 <= obs]
    y_m, p_m = labels.loc[mature["id"]].to_numpy(), mature["proba"].to_numpy()
    bs = [roc_auc_score(y_m[k], p_m[k]) for k in (rng.integers(0, len(y_m), len(y_m)) for _ in range(rep))]
    return len(mature), roc_auc_score(y_m, p_m), *np.percentile(bs, [2.5, 97.5])

dates = [100, 110, 120, 130, 140, 150]
res = pd.DataFrame([(o, *performance_on_date(o)) for o in dates], columns=["observation day", "labeled", "AUC", "low", "high"])
res["width"] = res["high"] - res["low"]
print(res.round(3).to_string(index=False))
```
<!--output-->
```text
 observation day  labeled   AUC   low  high  width
             100      440 0.884 0.834 0.925  0.092
             110      840 0.871 0.837 0.904  0.067
             120     1240 0.874 0.849 0.897  0.048
             130     1640 0.874 0.849 0.898  0.049
             140     2040 0.881 0.858 0.899  0.041
             150     2400 0.888 0.871 0.907  0.036
```


**Reading the result.** The interval narrows as predictions mature: from a width of 0.092 on day 100 to 0.036 on day 150; we have an interval narrower than 0.06 from day 120 on. **This is the delay of the real metric**: a model deployed on day 0 can be judged reliably only after more than three months.

**Step 3: the estimate without labels, week by week.** We compare the expected precision of the flagged customers (score of at least 0.30; the mean of their probabilities) with the precision actually observed **once all the labels have arrived**.

```python
log["churned"] = labels.loc[log["id"]].to_numpy()
log["week"] = log["day"] // 7
flagged = log[log["proba"] >= 0.30]
by_week = flagged.groupby("week").agg(flagged=("proba", "size"), expected=("proba", "mean"), actual=("churned", "mean")).round(3)
print(by_week.to_string())
```
<!--output-->
```text
      flagged  expected  actual
week                           
0          34     0.606   0.618
1          40     0.601   0.500
2          35     0.631   0.657
3          42     0.609   0.786
4          34     0.623   0.500
5          41     0.581   0.561
6          44     0.637   0.477
7          42     0.626   0.643
8          29     0.601   0.621
```

**Question.** The columns `expected` and `actual` vary from one week to the next; is the gap between them larger than what chance explains with about forty flagged customers? Compute the standard error $\sqrt{p(1-p)/n}$ for one week and compare. *(With $p\approx0.6$ and $n\approx40$, the standard error is about 0.08: gaps of 5 to 15 points prove nothing. Only weeks 3 and 6, with 18 and 16 points, slightly exceed two standard errors, one upward and the other downward: over nine weeks, that deserves a look, not an alarm.)*

### Application 4.5 — Orchestrating a training pipeline

*Sections 4.4 and 4.1 of the book.* **Goal**: declare the graph "load → validate → train → evaluate → publish" in the mini-orchestrator, observe retries, skipped tasks and backfilling, and check that publishing is idempotent.

**Step 1: the tasks.** Each run ("logical day") trains a logistic regression on a snapshot of the training data. Two incidents are scheduled: on day 1, loading fails twice (a transient outage); on day 2, the snapshot is **truncated** (150 customers instead of 3,000), too small to give a good model. Publishing writes to a JSON registry by **updating by key** (idempotent).

```python
ORCH = os.path.join(WORK, "orch"); os.makedirs(ORCH, exist_ok=True)
registry_json = os.path.join(ORCH, "registry.json")
TRUNCATED, OUTAGES, attempts_made, trained = {2}, {1: 2}, {}, {}

def snapshot(day):
    n = 150 if day in TRUNCATED else 3000
    return Xtr.sample(n, random_state=day)

orch = MiniOrchestrator(retries=2)

@orch.task("load")
def load(day):
    attempts_made[day] = attempts_made.get(day, 0) + 1
    if attempts_made[day] <= OUTAGES.get(day, 0):
        raise ConnectionError("warehouse unreachable")
    snapshot(day).to_csv(os.path.join(ORCH, f"snap_{day}.csv"))

@orch.task("validate", depends_on=["load"])
def validate(day):
    assert len(pd.read_csv(os.path.join(ORCH, f"snap_{day}.csv"))) >= 1000, "snapshot too small"

@orch.task("train", depends_on=["validate"])
def train(day):
    snap = pd.read_csv(os.path.join(ORCH, f"snap_{day}.csv"), index_col=0)
    trained[day] = model_v1(dict(d, Xtr=snap, ytr=ytr.loc[snap.index]))

@orch.task("evaluate", depends_on=["train"])
def evaluate(day):
    auc = roc_auc_score(yte, trained[day].predict_proba(Xte)[:, 1])
    assert auc >= 0.85, f"AUC {auc:.3f} below the threshold"

@orch.task("publish", depends_on=["evaluate"])
def publish(day):
    reg = json.load(open(registry_json)) if os.path.exists(registry_json) else {}
    reg[str(day)] = {"auc": round(roc_auc_score(yte, trained[day].predict_proba(Xte)[:, 1]), 4)}       # key = day: overwrites, does not append
    json.dump(reg, open(registry_json, "w"))
```

**Step 2: four days of runs.**

```python
states = {j: orch.run(j) for j in range(4)}
print(pd.DataFrame(states).T.to_string())
orch_log = pd.DataFrame(orch.log, columns=["day", "task", "attempt", "state"])
print(orch_log[(orch_log["day"] == 1) & (orch_log["task"] == "load")].to_string(index=False))
```
<!--output-->
```text
  load validate    train evaluate  publish
0   ok       ok       ok       ok       ok
1   ok       ok       ok       ok       ok
2   ok   failed  skipped  skipped  skipped
3   ok       ok       ok       ok       ok
 day task  attempt                    state
   1 load        1 failed (ConnectionError)
   1 load        2 failed (ConnectionError)
   1 load        3                       ok
```

**Reading the result.** Day 1 succeeded in spite of the outage (three attempts for `load`); day 2 is stopped by the validation (**no retry can fix** a snapshot that is too small) and the three tasks that follow are skipped: no model trained on 150 customers was published.

**Step 3: fix and backfill.** The source is repaired. We rerun day 2 **only**; then, to check idempotence, we replay **all** the days and look at the registry.

```python
TRUNCATED.clear()
print("day 2 after the fix:", orch.run(2))
before = json.load(open(registry_json))
for j in range(4):
    orch.run(j)
after = json.load(open(registry_json))
print("registry keys:", sorted(after), "| identical after a full replay:", before == after)
```
<!--output-->
```text
day 2 after the fix: {'load': 'ok', 'validate': 'ok', 'train': 'ok', 'evaluate': 'ok', 'publish': 'ok'}
registry keys: ['0', '1', '2', '3'] | identical after a full replay: True
```


**Going further.** Replace the publishing task with a version that **appends** a line to a file at each call: replay the four days and count the lines. Which design rule of the book (4.4) does this illustrate?

### Application 4.6 — Tracking a hyperparameter search with MLflow

*Section 4.5 of the book.* **Goal**: record six runs, choose by **cross-validation**, register two versions in the registry, move an alias, and trace the chain back to the hash of the data.

**Step 1: the tracking store** (a temporary SQLite database) and the function that records a run. The model is saved in the `skops` format, which requires us to **declare** the types we accept to reload.

```python
import logging, mlflow, mlflow.sklearn
from mlflow.tracking import MlflowClient
from sklearn.base import clone
from sklearn.model_selection import cross_val_score
logging.getLogger("mlflow").setLevel(logging.ERROR)
APPROVED = ["numpy.dtype", "functools.partial", "sklearn.utils.validation.check_array",
            "sklearn.ensemble._hist_gradient_boosting.predictor.TreePredictor"]
mlflow.set_tracking_uri(f"sqlite:///{WORK}/mlflow.db")
mlflow.create_experiment("search", artifact_location=f"file://{WORK}/artifacts"); mlflow.set_experiment("search")

def record_run(name, model, params):
    with mlflow.start_run(run_name=name):
        mlflow.log_params({**params, "seed": 0, "data_hash": hash_file("data/customers_ml.csv")})
        mlflow.log_metric("auc_cv", cross_val_score(model, Xtr, ytr, cv=3, scoring="roc_auc").mean())
        mlflow.log_metric("auc_test", roc_auc_score(yte, model.fit(Xtr, ytr).predict_proba(Xte)[:, 1]))
        mlflow.sklearn.log_model(model, name="model", skops_trusted_types=APPROVED)
```

**Step 2: six runs drawn at random** from a grid (learning rate × maximum number of leaves).

```python
grid = [(lr, nl) for lr in (0.03, 0.05, 0.1, 0.2) for nl in (7, 15, 31)]
choice = np.random.default_rng(0).choice(len(grid), 6, replace=False)
for k in choice:
    lr, nl = grid[k]
    record_run(f"hgb lr={lr} leaves={nl}", clone(v2).set_params(clf__learning_rate=lr, clf__max_leaf_nodes=nl),
               {"clf__learning_rate": lr, "clf__max_leaf_nodes": nl})
runs = mlflow.search_runs(experiment_names=["search"], order_by=["metrics.auc_cv DESC"])
print(runs[["tags.mlflow.runName", "metrics.auc_cv", "metrics.auc_test"]].round(4).rename(columns=lambda c: c.split(".")[-1]).to_string(index=False))
```
<!--output-->
```text
              runName  auc_cv  auc_test
 hgb lr=0.05 leaves=7  0.8953    0.9044
 hgb lr=0.03 leaves=7  0.8932    0.9005
hgb lr=0.05 leaves=15  0.8930    0.9023
hgb lr=0.05 leaves=31  0.8907    0.8977
hgb lr=0.03 leaves=31  0.8901    0.8952
 hgb lr=0.1 leaves=15  0.8879    0.9000
```

**Step 3: the registry.** We register the best and the second-best run as versions 1 and 2 of the model `churn_hgb`, give the alias `champion` to version 1 and `challenger` to version 2, promote the challenger, then roll back.

```python
reg = MlflowClient()
v_a = mlflow.register_model(f"runs:/{runs.loc[0, 'run_id']}/model", "churn_hgb").version
v_b = mlflow.register_model(f"runs:/{runs.loc[1, 'run_id']}/model", "churn_hgb").version
reg.set_registered_model_alias("churn_hgb", "champion", v_a); reg.set_registered_model_alias("churn_hgb", "challenger", v_b)
aliases = lambda: {a: reg.get_model_version_by_alias("churn_hgb", a).version for a in ("champion", "challenger")}
print("start    :", aliases())
reg.set_registered_model_alias("churn_hgb", "champion", v_b); print("promotion:", aliases())
reg.set_registered_model_alias("churn_hgb", "champion", v_a); print("rollback :", aliases())
```
<!--output-->
```text
start    : {'champion': 1, 'challenger': 2}
promotion: {'champion': 2, 'challenger': 2}
rollback : {'champion': 1, 'challenger': 2}
```

**Step 4: tracing the chain back.** Starting from the alias `champion`, we find the run, its parameters and the hash of the data; we compare that hash with the one of the current file, and check that the model reloaded through the alias gives the same probabilities as the run's model.

```python
vc = reg.get_model_version_by_alias("churn_hgb", "champion")
run = reg.get_run(vc.run_id)
print("parameters:", {k: v for k, v in run.data.params.items() if k.startswith("clf")}, "| identical data:",
      run.data.params["data_hash"] == hash_file("data/customers_ml.csv"))
loaded = mlflow.sklearn.load_model("models:/churn_hgb@champion")
print("largest gap with the run's model:", float(np.abs(loaded.predict_proba(Xte)[:, 1] - mlflow.sklearn.load_model(f"runs:/{vc.run_id}/model").predict_proba(Xte)[:, 1]).max()))
```
<!--output-->
```text
parameters: {'clf__learning_rate': '0.05', 'clf__max_leaf_nodes': '7'} | identical data: True
largest gap with the run's model: 0.0
```


**Questions.** (a) Is the best run in cross-validation also the best on the test set? If it were not, which one should we believe, and why? (b) What is still missing from this chain for the run to be **fully** reproducible (4.1)? *(Answers: (a) yes, here; if the two disagreed, we would believe cross-validation, because the test set is there to judge **once**; (b) the version of the code (the commit number) and that of the environment, which should be added as tags of the run.)*

### Application 4.7 — A quality gate, a "continuous integration" and a protected service

*Section 4.6 of the book.* **Goal**: write the gate that decides whether a candidate is published, run it the way a CI tool would (a program whose **exit code** says whether all is well), load the configuration from the environment, and protect an API with a key and a rate limit.

**Step 1: the gate.** A candidate is published if it reaches a floor **and** does not regress relative to the champion.

```python
def quality_gate(candidate, champion, batch, y, floor=0.85, tolerance=0.005):
    auc_c, auc_p = (roc_auc_score(y, m.predict_proba(batch)[:, 1]) for m in (candidate, champion))
    verdicts = {f"AUC ≥ {floor}": auc_c >= floor, f"regression ≤ {tolerance}": auc_c >= auc_p - tolerance}
    return all(verdicts.values()), round(auc_c, 3), verdicts

weak = model_v1(dict(d, Xtr=Xtr.iloc[:300], ytr=ytr.iloc[:300]))                         # trained on 300 customers only
for name, cand in [("boosting (v2)", v2), ("logistic on 300 customers", weak)]:
    ok, auc, verdicts = quality_gate(cand, v1, Xte, yte)
    print(f"{name:26s} AUC {auc} → {'published' if ok else 'REJECTED'}  {verdicts}")
```
<!--output-->
```text
boosting (v2)              AUC 0.893 → published  {'AUC ≥ 0.85': True, 'regression ≤ 0.005': True}
logistic on 300 customers  AUC 0.818 → REJECTED  {'AUC ≥ 0.85': False, 'regression ≤ 0.005': False}
```

**Step 2: like a CI tool.** A continuous integration tool does not read a printout: it launches a program and looks at its **exit code** (0: all is well; anything else: failure, the chain stops). We write the check in a small script, which we run in a **separate process** for each of the two candidates.

```python
import subprocess
script = os.path.join(WORK, "check.py")
open(script, "w").write('''import sys, joblib
sys.path.insert(0, "build")
from tools_ch04 import load_data
from sklearn.metrics import roc_auc_score
d = load_data()
auc = roc_auc_score(d["yte"], joblib.load(sys.argv[1]).predict_proba(d["Xte"])[:, 1])
print(f"AUC {auc:.3f}")
sys.exit(0 if auc >= 0.85 else 1)
''')
for name, cand in [("boosting", v2), ("weak", weak)]:
    path = os.path.join(WORK, f"cand_{name}.joblib"); joblib.dump(cand, path)
    r = subprocess.run([sys.executable, script, path], capture_output=True, text=True)
    print(f"{name:9s} → exit code {r.returncode} ({r.stdout.strip()})")
```
<!--output-->
```text
boosting  → exit code 0 (AUC 0.893)
weak      → exit code 1 (AUC 0.818)
```

**Step 3: configuration through the environment.** The values that change between test and production are read from the environment; if a required value is missing, that is an **immediate error**.

```python
def load_config(env):
    return {"alias": env.get("MODEL_ALIAS", "champion"), "threshold": float(env.get("ALERT_THRESHOLD", "0.30")),
            "registry": env["REGISTRY_URL"]}

for env in ({"REGISTRY_URL": "sqlite:///example", "ALERT_THRESHOLD": "0.25"}, {"MODEL_ALIAS": "challenger"}):
    try:
        print(load_config(env))
    except KeyError as e:
        print("incomplete configuration, missing variable:", e)
```
<!--output-->
```text
{'alias': 'champion', 'threshold': 0.25, 'registry': 'sqlite:///example'}
incomplete configuration, missing variable: 'REGISTRY_URL'
```

**Step 4: a protected API.** Every call must present a key; each key is limited to three calls.

```python
from fastapi import FastAPI, Header, HTTPException
protected, calls = FastAPI(), {}
KEYS = {"test-key"}                                                       # example only: never put a secret in the code

@protected.get("/score")
def score(x_api_key: str = Header(default="")):
    if x_api_key not in KEYS:
        raise HTTPException(401, "missing or invalid key")
    calls[x_api_key] = calls.get(x_api_key, 0) + 1
    if calls[x_api_key] > 3:
        raise HTTPException(429, "too many requests")
    return {"ok": True}

cp = TestClient(protected)
codes = [cp.get("/score").status_code, cp.get("/score", headers={"x-api-key": "wrong"}).status_code]
codes += [cp.get("/score", headers={"x-api-key": "test-key"}).status_code for _ in range(4)]
print(codes)
```
<!--output-->
```text
[401, 401, 200, 200, 200, 429]
```


**Reading the result.** The candidate trained on 300 customers is rejected both by the floor and by the non-regression rule; the CI script exits with code 1 and the chain stops. The 401 is returned **before** any computation, the 429 **from the fourth** valid call on.

### Application 4.8 — A month of production: which features drifted, and does it matter?

*Section 4.7 of the book.* **Goal**: find which features drift (PSI), **weight** them by their importance, compare the alert on the inputs with the alert on performance, and measure how sensitive the PSI is to the binning.

**Step 1: the PSI of each feature, week 4, feature drift (scenario `covariate`).**

```python
Xw, yw = week(d, v2, 4, "covariate")
psis = pd.Series({c: psi(Xtr[c], Xw[c]) for c in d["num"]}).sort_values(ascending=False)
print(psis.round(3).head(6).to_string())
```
<!--output-->
```text
promo_share             0.795
average_satisfaction    0.713
promos_received_12m     0.460
average_order           0.258
support_tickets_12m     0.169
email_open_rate         0.161
```

**Step 2: weighting by importance.** A feature that drifts but weighs little in the model matters less. We measure importance by **permutation** on the test set (the drop in AUC when we shuffle the feature, Volume III).

```python
from sklearn.inspection import permutation_importance
imp = pd.Series(permutation_importance(v2, Xte, yte, scoring="roc_auc", n_repeats=3, random_state=0).importances_mean, index=COLUMNS)
tab = pd.DataFrame({"PSI": psis, "importance": imp[psis.index]}).head(8)
print(tab.round(3).to_string())
```
<!--output-->
```text
                        PSI  importance
promo_share           0.795       0.017
average_satisfaction  0.713       0.039
promos_received_12m   0.460       0.002
average_order         0.258       0.001
support_tickets_12m   0.169       0.000
email_open_rate       0.161      -0.000
spend_12m             0.101       0.055
age                   0.097       0.060
```


**Reading the result.** The features that drift the most (the share of purchases on promotion, satisfaction) are **not** the most important ones for the model. Those are recency, absent from this table because it barely moves (importance 0.081, PSI 0.017), and then age (PSI 0.097). A very high PSI on an unimportant feature is a signal to watch, not a reason to panic: weighting by importance avoids needless alerts.

**Step 3: alert on the inputs versus alert on performance.** For each scenario and each week, we raise an "input" alert if the PSI of the share of purchases on promotion exceeds 0.25, and a "performance" alert if the AUC (labels arrived) has lost more than 0.05 compared with week 1.

```python
rows = []
for scenario in ("covariate", "concept"):
    auc1 = None
    for k in range(1, 5):
        Xw, yw = week(d, v2, k, scenario)
        auc = roc_auc_score(yw, v2.predict_proba(Xw)[:, 1]); auc1 = auc1 or auc
        rows.append((scenario, k, round(psi(Xtr["promo_share"], Xw["promo_share"]), 3), round(auc, 3),
                     psi(Xtr["promo_share"], Xw["promo_share"]) > 0.25, auc < auc1 - 0.05))
res = pd.DataFrame(rows, columns=["scenario", "week", "PSI promo", "AUC", "input alert", "performance alert"])
print(res.to_string(index=False))
```
<!--output-->
```text
 scenario  week  PSI promo   AUC  input alert  performance alert
covariate     1      0.015 0.876        False              False
covariate     2      0.106 0.859        False              False
covariate     3      0.345 0.869         True              False
covariate     4      0.795 0.857         True              False
  concept     1      0.015 0.876        False              False
  concept     2      0.023 0.847        False              False
  concept     3      0.008 0.808        False               True
  concept     4      0.002 0.776        False               True
```


**Reading the result.** Under feature drift, the alert on the inputs goes off and the alert on performance **does not**: the model is still good. Under concept drift, it is the other way around: **no alert on the inputs**, but performance collapses. Neither alert is enough on its own; both must be monitored.

**Step 4: the PSI depends on the binning.** Same feature, same week, three numbers of bins.

```python
Xw, _ = week(d, v2, 4, "covariate")
print({k: round(psi(Xtr["promo_share"], Xw["promo_share"], k=k), 3) for k in (5, 10, 20)})
```
<!--output-->
```text
{5: 0.753, 10: 0.795, 20: 0.815}
```

**Question.** Are the thresholds of 0.1 and 0.25 laws? What should change if we go from 10 to 20 bins? *(No: they are conventional benchmarks, calibrated for about 10 bins and samples of at least a few hundred; finer binning increases the PSI for the same sample sizes, and the thresholds must be recalibrated on quiet periods.)*

### Application 4.9 — A complete chain, from training to monitoring

*Sections 4.1 to 4.7 of the book.* **Goal**: assemble the chapter's building blocks into a single path: a candidate is trained, tested, put through the quality gate, registered, served by an API, logged in production, then judged when the labels arrive. Each step **stops** if its check fails.

```python
report = {}
# 1. candidate and data tests
candidate = clone(v2).set_params(clf__learning_rate=0.05)
test_results = check(Xte, v2)
report["data tests"] = all(v for v in test_results.values() if v is not None)
# 2. quality gate (against the champion v1)
candidate.fit(Xtr, ytr)
gate_ok, auc_cand, _ = quality_gate(candidate, v1, Xte, yte)
report["quality gate"] = gate_ok
assert all(report.values()), report                                             # otherwise the chain stops here
```

```python
# 3. registration in the registry (tracking + version + alias)
mlflow.create_experiment("chain", artifact_location=f"file://{WORK}/artifacts_chain"); mlflow.set_experiment("chain")
record_run("candidate lr=0.05", clone(v2).set_params(clf__learning_rate=0.05), {"clf__learning_rate": 0.05})
run_id = mlflow.search_runs(experiment_names=["chain"]).loc[0, "run_id"]
version = mlflow.register_model(f"runs:/{run_id}/model", "churn_chain").version
reg.set_registered_model_alias("churn_chain", "champion", version)
report["registry: champion alias"] = reg.get_model_version_by_alias("churn_chain", "champion").version == version
# 4. service: the model is loaded from the alias, then served by the API
in_service = mlflow.sklearn.load_model("models:/churn_chain@champion")
service_path = os.path.join(WORK, "service.joblib"); joblib.dump(in_service, service_path)
api2 = TestClient(create_app(service_path, COLUMNS, version=f"registry-v{version}"))
report["service: /health"] = api2.get("/health").status_code == 200
```

```python
# 5. production: 300 logged requests (days 0 to 5, 50 customers a day)
log2 = os.path.join(WORK, "log2.jsonl")
for i in range(300):
    resp = api2.post("/predict", json=row_json(Xpool.iloc[i])).json()
    log_prediction(log2, i, i // 50, row_json(Xpool.iloc[i]), resp["probability"], resp["version"])
j2 = pd.read_json(log2, lines=True)
# 6. the labels arrive: real performance and input drift
y_prod = d["ypool"][j2["id"].to_numpy()]
auc_prod = roc_auc_score(y_prod, j2["proba"])
psi_max = max(psi(Xtr[c], Xpool.iloc[:300][c]) for c in d["num"])
report["real performance ≥ 0.80"] = bool(auc_prod >= 0.80)
report["input drift (max PSI < 0.25)"] = bool(psi_max < 0.25)
print(pd.Series(report).to_string())
print(f"Test AUC of the candidate: {auc_cand} | AUC on 300 labeled predictions: {auc_prod:.3f} | largest PSI: {psi_max:.3f}")
```
<!--output-->
```text
data tests                      True
quality gate                    True
registry: champion alias        True
service: /health                True
real performance ≥ 0.80         True
input drift (max PSI < 0.25)    True
Test AUC of the candidate: 0.898 | AUC on 300 labeled predictions: 0.901 | largest PSI: 0.079
```


**Reading the result.** The path passes every check. Notice two things. First, the AUC on **only 300 predictions** carries a large uncertainty (application 4.4): it serves to check that nothing has collapsed, not to rank two versions. Second, each line of the report corresponds to a section of the chapter: tests and gate (4.1, 4.6), registry (4.5), service (4.2), log and labels (4.3), drift (4.7).

**Going further.** Break one step on purpose (send the recency in weeks at step 5; train the candidate on 300 customers; change `0.80` to `0.95`) and note **which line of the report fails first**, and whether it is the one you expected.

## Exercises

### Exercise 4.1 ⭐ — What is missing to reproduce it? (section 4.1)

For each of the three situations, say which of the five items on the reproducibility list (seeds, versions, fingerprint of the data, configuration, code) is missing. (a) When last week's model is retrained on the same data with the same code, a random forest returns slightly different probabilities. (b) After an update of the environment, the AUC drops by 0.01 although nothing has changed in the code or in the data. (c) A data file was corrected by hand on someone's computer; nobody knows whether a given model was trained before or after the correction.

### Exercise 4.2 ⭐⭐ — A satisfaction scale that changes (section 4.1)

Average satisfaction is rated from 1 to 5 at training time. A new export channel sends it **as a percentage** (rating × 20). Measure, for the logistic regression `v1` and for the boosting `v2`, the AUC and the mean predicted probability on the test set. Which of the two models is more sensitive to this error, and why?

### Exercise 4.3 ⭐⭐ — Exporting the logistic regression to ONNX (section 4.2)

Build by hand the ONNX graph of the linear part of `v1` (matrix product with bias, then sigmoid), run it with `onnxruntime` on the **prepared** features, and measure the gap with `predict_proba`. What happens if we send the graph the **unprepared** features (without imputation or scaling)?

### Exercise 4.4 ⭐⭐ — Latency, throughput, availability (sections 4.2 and 4.3)

(a) The website sends 300 requests per second, each one takes 80 ms, and a pod handles 5 at a time. How many pods are needed, with a 25% margin? (b) An availability objective of 99.9% over 30 days: how many minutes of downtime does the error budget allow? (c) A page makes three successive calls to the service; each call has a 95% chance of being under the p95 percentile (by definition). What is the probability that all three are, assuming the calls are independent? What does this tell us about the service commitment?

### Exercise 4.5 ⭐⭐⭐ — Choosing the cheapest alert rule (section 4.3)

We monitor the daily mean score of a service (200 customers a day). The first 30 days serve as the reference; a moderate drift starts on day 61 (the one in the book). Compare five rules: $|z|>2$, $|z|>2.5$, $|z|>3$, and the first two required **two days in a row**. Each false alarm (over the 30 quiet days that follow the reference) costs 1 unit, each day of detection delay costs 3 units. Which rule minimizes the mean cost over 150 simulated histories?

### Exercise 4.6 ⭐⭐ — Making a publication idempotent (section 4.4)

A "publish" task appends the scores of the day to the end of a single file. After a retry, the scores of the day appear twice. Write two versions of the task, the old one and an **idempotent** one (one partition per day, which we overwrite), then prove the difference by running each version twice for the same day.

### Exercise 4.7 ⭐⭐ — A single byte changes everything... or almost (section 4.5)

Create a copy of the data file in which the age of five customers is increased by 1. Compare the hashes of the two files, then train `v1` on each of the two versions: by how much do the test AUC and the predicted probabilities change? What do you conclude about the usefulness of the hash, rather than a comparison of performance, for traceability?

### Exercise 4.8 ⭐⭐ — Testing the edge cases of an API (section 4.6)

Write contract tests for `/predict_batch`: (a) an empty list, (b) a single customer, (c) a list of 10 customers of whom the **fourth** is invalid (17 years old), (d) a customer with an extra, unknown field. Which status codes do you expect? For (c), where does the error message point to the faulty item?

### Exercise 4.9 ⭐⭐ — Limiting the rate per time window (section 4.6)

Write a **fixed-window** rate limiter: at most 3 calls per key and per 60-second window. So that it can be tested without waiting, the function receives the current time as an argument. Check: three calls accepted, the fourth refused, then accepted again in the next window.

### Exercise 4.10 ⭐⭐ — A PSI by hand (section 4.7)

The reference has shares $p=(0.4,\,0.3,\,0.2,\,0.1)$ in four bins, the recent period $q=(0.25,\,0.25,\,0.25,\,0.25)$. Compute the PSI and the contribution of each bin, and check that the PSI is the sum of $\mathrm{KL}(q\|p)$ and $\mathrm{KL}(p\|q)$. Which bin contributes the most?

### Exercise 4.11 ⭐⭐⭐ — Feedback loop and control group (section 4.7)

On the test set, simulate a retention campaign: the customers to whom `v2` gives a score of at least 0.30 are retained (and therefore labeled "did not churn") with a probability of 75%, **except** a control group of 10% drawn at random, which does not receive the campaign. Compare the AUC of `v2` measured (a) on the original labels (no campaign), (b) on the labels of all customers after the campaign, (c) on the control group only. Which measure is the least biased, and why?

### Exercise 4.12 ⭐⭐⭐ — Writing a retraining policy (section 4.7)

Propose a retraining rule based on measured performance (AUC lost compared with week 1) and apply it to the book's two scenarios (feature drift, concept drift): in which week does it trigger? Complete it with the four items that a **written** policy must contain.

## Solutions

### Solution 4.1

(a) **The seeds**: without a fixed seed, the randomness of the forest (bootstrap samples, features drawn) changes at each training. (b) **The versions** of the libraries: an update changed a calculation (an optimization algorithm, a default value) although the code did not move. (c) **The fingerprint of the data**: without a hash recorded with the model, we cannot tell which version of the file produced it.

### Solution 4.2

```python
Xs = Xte.assign(average_satisfaction=Xte["average_satisfaction"] * 20)
rows = []
for name, m in (("v1 (logistic)", v1), ("v2 (boosting)", v2)):
    p0, p1 = m.predict_proba(Xte)[:, 1], m.predict_proba(Xs)[:, 1]
    rows.append((name, roc_auc_score(yte, p0), roc_auc_score(yte, p1), p0.mean(), p1.mean()))
print(pd.DataFrame(rows, columns=["model", "correct AUC", "AUC with ×20", "correct mean proba", "mean proba with ×20"]).round(3).to_string(index=False))
```
<!--output-->
```text
        model  correct AUC  AUC with ×20  correct mean proba  mean proba with ×20
v1 (logistic)        0.867         0.699               0.131                0.013
v2 (boosting)        0.893         0.858               0.119                0.097
```


Logistic regression is **linear** in the scaled feature: an average satisfaction multiplied by 20 lands about 98 standard deviations above the training mean, instead of within a few standard deviations of it; the model **extrapolates** linearly, and this one term crushes all the others (AUC of 0.699 instead of 0.867, mean probability of 1.3%). The trees of the boosting, for their part, **saturate**: any value above the maximum seen in training falls beyond the last split, and the prediction stops changing (AUC of 0.858 instead of 0.893). A tree-based model is therefore more **robust** to this type of error, but not immune: it now treats every customer with a rating as perfectly satisfied.

### Solution 4.3

```python
import onnx, onnxruntime as ort
from onnx import helper, TensorProto, numpy_helper
Z = v1.named_steps["pre"].transform(Xte); Z = Z.toarray() if hasattr(Z, "toarray") else Z
clf = v1.named_steps["clf"]; W, b = clf.coef_.T.astype(np.float32), clf.intercept_.astype(np.float32)
graph = helper.make_graph([helper.make_node("Gemm", ["Z", "W", "b"], ["lin"]), helper.make_node("Sigmoid", ["lin"], ["p"])], "churn",
                          [helper.make_tensor_value_info("Z", TensorProto.FLOAT, [None, W.shape[0]])],
                          [helper.make_tensor_value_info("p", TensorProto.FLOAT, [None, 1])],
                          [numpy_helper.from_array(W, "W"), numpy_helper.from_array(b, "b")])
onnx_model = helper.make_model(graph, opset_imports=[helper.make_opsetid("", 13)]); onnx_model.ir_version = 8
onnx.checker.check_model(onnx_model)
session = ort.InferenceSession(onnx_model.SerializeToString(), providers=["CPUExecutionProvider"])
p_onnx = session.run(None, {"Z": Z.astype(np.float32)})[0][:, 0]
gap = float(np.abs(p_onnx - v1.predict_proba(Xte)[:, 1]).max())
raw = Xte[d["num"]].fillna(0).to_numpy(np.float32)                                       # raw numeric features, no imputation or scaling
raw = np.column_stack([raw, np.zeros((len(raw), Z.shape[1] - raw.shape[1]), np.float32)])
p_raw = session.run(None, {"Z": raw})[0][:, 0]
print("largest gap with predict_proba:", f"{gap:.1e}", "| AUC of the graph on raw inputs:", round(roc_auc_score(yte, p_raw), 3))
```
<!--output-->
```text
largest gap with predict_proba: 1.9e-07 | AUC of the graph on raw inputs: 0.713
```


On the **prepared** features, the graph returns the same probabilities as scikit-learn to within 1.9e-07 (single precision). On the **unprepared** features, the output no longer means anything (AUC of 0.713, mean probability of 47.9%): the graph contains only the linear part; **the preparation is part of the model** and must be exported, or redone identically when serving (4.1).

### Solution 4.4

```python
L = 300 * 0.080
pods = math.ceil(1.25 * L / 5)
budget = (1 - 0.999) * 30 * 24 * 60
p_three = 0.95 ** 3
print(f"(a) simultaneous requests L = {L:.0f}; pods = ceil(1.25 × {L:.0f} / 5) = {pods}")
print(f"(b) error budget = {budget:.1f} minutes")
print(f"(c) probability that all three calls are under the p95 = {p_three:.3f}")
```
<!--output-->
```text
(a) simultaneous requests L = 24; pods = ceil(1.25 × 24 / 5) = 6
(b) error budget = 43.2 minutes
(c) probability that all three calls are under the p95 = 0.857
```

(a) Little's law gives $L=\lambda W=300\times0.08=24$ simultaneous requests; at 5 per pod with a 25% margin, $\lceil 1.25\times24/5\rceil=6$ pods. (b) $0.001\times30\times24\times60=43.2$ minutes per month: going from 99.5% to 99.9% divides the budget by five. (c) $0.95^3\approx0.857$: even if each call meets its objective 95 times out of 100, **the whole page meets it only 86 times out of 100**. A service commitment must therefore be set on the **complete journey** the user goes through, not only on each call.

### Solution 4.5

```python
s2all = v2.predict_proba(Xpool)[:, 1]
def zs(s):
    s = s.fillna(s.median()); return ((s - s.mean()) / s.std()).to_numpy()
w_drift = np.exp(0.15 * (zs(Xpool["promo_share"]) - zs(Xpool["average_satisfaction"]))); w_drift /= w_drift.sum()

def history(seed):
    rng = np.random.default_rng(seed)
    m = np.array([s2all[rng.choice(len(Xpool), 200, p=None if t < 60 else w_drift)].mean() for t in range(90)])
    return (m - m[:30].mean()) / m[:30].std(ddof=1)

RULES = {"2σ": (2, 1), "2.5σ": (2.5, 1), "3σ": (3, 1), "2σ two days": (2, 2), "2.5σ two days": (2.5, 2)}
def triggers(z, threshold, consec):
    a = np.abs(z) > threshold
    return a if consec == 1 else a & np.r_[False, a[:-1]]

results = {r: [] for r in RULES}
for h in range(150):
    z = history(9000 + h)
    for r, (threshold, consec) in RULES.items():
        a = triggers(z, threshold, consec)
        pos = np.flatnonzero(a[60:])
        results[r].append((a[30:60].sum(), pos[0] + 1 if len(pos) else 30))     # (false alarms, delay; 30 if not detected)
avg = pd.DataFrame({r: np.mean(v, axis=0) for r, v in results.items()}, index=["false alarms", "delay (days)"]).T
for name, (c_false, c_delay) in {"cost A (1 per false alarm, 3 per day of delay)": (1, 3), "cost B (30 per false alarm, 3 per day of delay)": (30, 3)}.items():
    avg[name.split(' (')[0]] = c_false * avg["false alarms"] + c_delay * avg["delay (days)"]
print(avg.round(1).to_string())
```
<!--output-->
```text
               false alarms  delay (days)  cost A  cost B
2σ                      1.7           5.9    19.4    68.9
2.5σ                    0.5          11.1    33.8    48.9
3σ                      0.2          17.7    53.4    58.6
2σ two days             0.1          19.9    59.8    62.3
2.5σ two days           0.0          26.5    79.5    79.9
```


With the costs of the exercise (cost A), the rule that minimizes the mean cost is "2σ" (mean cost 19.4). **The result depends on the costs**: if a false alarm costs 30 units (a night on call) instead of 1 (cost B), the best rule is no longer the same: "2.5σ" (mean cost 48.9). There is no "right threshold" as such, only a threshold suited to the relative cost of the two errors: change the costs in the code to check it.

### Solution 4.6

```python
folder = os.path.join(WORK, "ex46"); os.makedirs(os.path.join(folder, "partitions"), exist_ok=True)
single_file = os.path.join(folder, "scores.csv")
day_scores = pd.DataFrame({"id": range(40), "proba": v2.predict_proba(Xpool.iloc[:40])[:, 1]})

def publish_append(day, df):                                                  # not idempotent: appends at the end
    df.assign(day=day).to_csv(single_file, mode="a", header=not os.path.exists(single_file), index=False)

def publish_partition(day, df):                                               # idempotent: overwrites the day's partition
    df.assign(day=day).to_csv(os.path.join(folder, "partitions", f"day={day}.csv"), index=False)

for _ in range(2):
    publish_append(0, day_scores); publish_partition(0, day_scores)
n_append = len(pd.read_csv(single_file))
n_part = sum(len(pd.read_csv(os.path.join(folder, "partitions", f))) for f in os.listdir(os.path.join(folder, "partitions")))
print("rows after two runs of day 0: by appending", n_append, "| by partition", n_part)
```
<!--output-->
```text
rows after two runs of day 0: by appending 80 | by partition 40
```

The appending version contains **80 rows** for 40 customers: each retry duplicates the data. The partition version contains **40**, however many times it runs. The three ways to obtain idempotence (book, 4.4) are: overwrite the output of the day, do an *upsert* by key, or write to a temporary file and then rename it in one go.

### Solution 4.7

```python
copy = os.path.join(WORK, "customers_modified.csv")
tab = pd.read_csv("data/customers_ml.csv"); tab.loc[:4, "age"] += 1; tab.to_csv(copy, index=False)
h0, h1 = hash_file("data/customers_ml.csv", 16), hash_file(copy, 16)
d1 = load_data(copy); v1b = model_v1(d1)
p0 = v1.predict_proba(Xte)[:, 1]
p1 = v1b.predict_proba(d1["Xte"])[:, 1]
print("original hash:", h0, "| modified hash:", h1)
print("gap in test AUC:", round(roc_auc_score(yte, p0) - roc_auc_score(d1["yte"], p1), 5), "| largest gap in probability:", round(float(np.abs(p0 - p1).max()), 5))
```
<!--output-->
```text
original hash: 97dda0f4b5f2e993 | modified hash: cffd12d7f3bfc05c
gap in test AUC: -4e-05 | largest gap in probability: 0.00642
```

The two hashes have **nothing in common**, whereas the test AUC and the probabilities are almost identical: comparing performance does **not** tell us which version of the data was used, while the hash says so without ambiguity. This is why we record the hash of the data with each model (4.5): traceability is a property of **identity**, not of performance.

### Solution 4.8

```python
api8 = TestClient(create_app(path_v2, COLUMNS, version="2.0.0"))
customers10 = [row_json(Xte.iloc[i]) for i in range(10)]
cases = {"(a) empty list": [], "(b) one customer": customers10[:1],
         "(c) fourth one invalid": [{**c, "age": 17} if i == 3 else c for i, c in enumerate(customers10)],
         "(d) unknown field": [{**customers10[0], "unknown_field": 1}]}
for name, body in cases.items():
    r = api8.post("/predict_batch", json=body)
    detail = r.json().get("detail")
    print(f"{name:24s}→ {r.status_code}", "| loc:", detail[0]["loc"] if detail else "", "| probabilities:", len(r.json().get("probabilities", [])))
```
<!--output-->
```text
(a) empty list          → 200 | loc:  | probabilities: 0
(b) one customer        → 200 | loc:  | probabilities: 1
(c) fourth one invalid  → 422 | loc: ['body', 3, 'age'] | probabilities: 0
(d) unknown field       → 200 | loc:  | probabilities: 1
```

Expected: (a) 200 with an empty list (an empty batch is legitimate); (b) 200 with one probability; (c) **422**, and the error path `['body', 3, 'age']` points to the item in **position 3** (the fourth one): the message says exactly where the fault is; (d) 200, because pydantic **ignores** extra fields by default. This last behavior is a choice of contract: if we prefer a refusal, we must ask for it explicitly (`extra="forbid"`). An untested edge case (here, the empty list) is often the one that brings the service down in production.

### Solution 4.9

```python
class WindowLimiter:
    def __init__(self, max_calls=3, window=60):
        self.max, self.window, self.state = max_calls, window, {}

    def allow(self, key, now):
        start, n = self.state.get(key, (now, 0))
        if now - start >= self.window:                                      # new window
            start, n = now, 0
        if n >= self.max:
            self.state[key] = (start, n); return False
        self.state[key] = (start, n + 1); return True

lim = WindowLimiter()
sequence = [lim.allow("k", t) for t in (0, 10, 20, 30, 59)] + [lim.allow("k", t) for t in (61, 62)]
print(sequence)
assert sequence == [True, True, True, False, False, True, True]
```
<!--output-->
```text
[True, True, True, False, False, True, True]
```

Three calls go through, the fourth and the fifth (in the same 60-second window) are refused (the HTTP code would be 429), then calls go through again as soon as the next window opens. This version has a known flaw: a burst straddling two windows can let through **twice** the quota in a short time. A **sliding window** or a **token bucket** fixes this, at the price of a little more state to keep.

### Solution 4.10

```python
p = np.array([0.4, 0.3, 0.2, 0.1]); q = np.array([0.25, 0.25, 0.25, 0.25])
terms = (q - p) * np.log(q / p)
kl_qp, kl_pq = (q * np.log(q / p)).sum(), (p * np.log(p / q)).sum()
print("contributions:", terms.round(4), "| PSI =", round(terms.sum(), 4))
print("KL(q||p) + KL(p||q) =", round(kl_qp + kl_pq, 4), "| bin that contributes the most:", int(terms.argmax()) + 1)
assert abs(kl_qp + kl_pq - terms.sum()) < 1e-12
```
<!--output-->
```text
contributions: [0.0705 0.0091 0.0112 0.1374] | PSI = 0.2282
KL(q||p) + KL(p||q) = 0.2282 | bin that contributes the most: 4
```

The contributions are all positive (the two factors $(q_i-p_i)$ and $\ln(q_i/p_i)$ have the same sign), the PSI is their sum, and it coincides with $\mathrm{KL}(q\|p)+\mathrm{KL}(p\|q)$. Bin 4 contributes the most: its share goes from 10% to 25%, a ratio of 2.5, and the logarithm of the ratio is large even though the absolute gap (15 points) is the same as for bin 1 (which goes from 40% to 25%).

### Solution 4.11

```python
rng = np.random.default_rng(11)
s = v2.predict_proba(Xte)[:, 1]
is_flagged = s >= 0.30
control = rng.random(len(yte)) < 0.10
retained = is_flagged & ~control & (rng.random(len(yte)) < 0.75)
y_after = yte.copy(); y_after[retained] = 0
auc_original = roc_auc_score(yte, s); auc_all = roc_auc_score(y_after, s); auc_control = roc_auc_score(y_after[control], s[control])
print(pd.Series({"(a) original labels (no campaign)": auc_original, "(b) everyone, after the campaign": auc_all, "(c) control group only": auc_control}).round(3).to_string())
```
<!--output-->
```text
(a) original labels (no campaign)    0.893
(b) everyone, after the campaign     0.797
(c) control group only               0.853
```


Measure (b) falls to 0.797 although the model has not changed: the campaign **modified the labels** of the customers the model flags, and these retention "successes" are counted as errors of the model. Measure (c), made on the control group only (240 customers who did not receive the campaign), comes back to a value close to (a) (0.853 against 0.893), up to sampling noise (the group has only 240 customers, 39 of whom churned, so the AUC is not very precise there): it is the **only** one that estimates the model's performance as a predictor of risk in the absence of intervention. Hence the rule: set aside a small random control group (4.7), whose labels are used for measurement and for retraining.

### Solution 4.12

```python
rows = []
for scenario in ("covariate", "concept"):
    aucs = []
    for k in range(1, 5):
        Xw, yw = week(d, v2, k, scenario)
        aucs.append(roc_auc_score(yw, v2.predict_proba(Xw)[:, 1]))
    triggered = [k + 1 for k, a in enumerate(aucs) if a < aucs[0] - 0.05]
    rows.append((scenario, [round(a, 3) for a in aucs], triggered[0] if triggered else "never"))
print(pd.DataFrame(rows, columns=["scenario", "AUC by week", "first week triggered"]).to_string(index=False))
```
<!--output-->
```text
 scenario                  AUC by week first week triggered
covariate [0.876, 0.859, 0.869, 0.857]                never
  concept [0.876, 0.847, 0.808, 0.776]                    3
```


The rule "retrain as soon as the measured AUC has lost more than 0.05 compared with week 1" **never** triggers for feature drift (the model is still good: no need to pay for a retraining) and triggers in week 3 for concept drift. Be careful: that week is the one whose **labels have arrived**; in real life, with a 90-day delay, the decision is made only long after the drift began, hence the value of adding alerts on the inputs and on the score. A **written** policy must contain at least: (1) **the triggers** and their thresholds (performance, PSI on important features); (2) **the prior diagnosis** (an upstream bug or a real change?) and who makes it; (3) **the data** used (a recent window, a control group to avoid the feedback loop); (4) **the gates** the new model must pass (quality gate, progressive deployment, rollback), and who decides.


---

# Chapter 5: Data Engineering — exercises and applications

> 🧭 This workbook chapter goes with chapter 5 of the book. The **applications** go through, step by step, what the book summarized: a complete ETL, its SQL version, the incremental load, the quality rules, the data contract, the reconciliation of products and customers, lineage and pseudonymization, then data collection on a local site. The **exercises** (by hand first, then with code) have solutions at the end. Data: the four raw exports in `data/sources/` (orders, CRM, catalog, supplier) and their truth files (`truth_*.csv`). Prerequisites: sections 5.1 to 5.5 of the book, depending on the exercise.

## Setup

A single cell loads the raw data **as text** (we do not let the library guess) and the functions of the chapter, stored in `build/tools_ch05.py`: reading, typing of the orders, reject reasons, normalization of labels, local demo server, lineage log. The applications use them.

```python
import os, sys, re, hashlib, hmac, time, tempfile, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "build")
import numpy as np
import pandas as pd
import duckdb
from rapidfuzz import fuzz
from rapidfuzz.distance import Levenshtein, JaroWinkler
from tools_ch05 import *

raw = read_source("orders_export")
crm = read_source("customers_crm"); crm["crm_id"] = crm["crm_id"].astype(int)
catalog = read_source("product_catalog"); catalog["list_price"] = catalog["list_price"].astype(float)
supplier = read_source("product_supplier"); supplier["cost_price"] = supplier["cost_price"].astype(float)
known_customers, known_products = set(crm["crm_id"]), set(catalog["product_id"])
TMP = tempfile.mkdtemp(prefix="wb05_", dir=os.environ.get("TMPDIR"))         # intermediate files, deleted at the end
print({"orders": len(raw), "crm": len(crm), "catalog": len(catalog), "supplier": len(supplier)})
```
<!--output-->
```text
{'orders': 19700, 'crm': 5000, 'catalog': 48, 'supplier': 40}
```

## Applications

### Application 5.1 — An ETL step by step (sections 5.1.2 to 5.1.5)

**Goal.** Turn the 19,700 raw order rows into a clean table, accounting for **every** row we set aside.

**Step 1: extract without guessing, then look at what we read.** We keep everything as text and add loading metadata. A first profile shows the formats we meet.

```python
extracted = raw.copy()
extracted["_loaded_on"] = "2025-12-31"
extracted["_file"] = "orders_export.csv"
date_format = extracted["date"].map(lambda s: "YYYY-MM-DD" if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s)
                                    else "DD/MM/YYYY" if "/" in s else "MM-DD-YYYY")
print(date_format.value_counts().to_string())
print("prices with a decimal comma:", int(extracted["unit_price"].str.contains(",").sum()))
```
<!--output-->
```text
date
YYYY-MM-DD    11786
DD/MM/YYYY     5897
MM-DD-YYYY     2017
prices with a decimal comma: 5824
```

Three date formats coexist (59.8% in ISO format, 29.9% `DD/MM/YYYY`, 10.2% `MM-DD-YYYY`), and nearly one price in three (5,824 rows) uses a decimal comma: a "smart" read would have made its own guess for each of them.

**Step 2: type explicitly.** The `MM-DD-YYYY` format is ambiguous ("12-03-2025": December 3 or March 12?): we established, with the cash register team, that a hyphen signals the American format. This decision is **written down** in the function `parse_date`, not kept in somebody's head.

```python
typ = type_orders(extracted)
print(typ.dtypes.to_string())
print("unreadable dates:", int(typ["date"].isna().sum()), "| missing quantities:", int(typ["quantity"].isna().sum()))
```
<!--output-->
```text
order_id                int64
date           datetime64[us]
customer_id             int64
product_id                str
quantity              float64
unit_price            float64
_loaded_on                str
_file                     str
unreadable dates: 0 | missing quantities: 286
```

**Step 3: deduplicate, then reject with a reason.** We count at each step so that we can write the conservation equation.

```python
no_exact_dup = typ.drop_duplicates()
unique = no_exact_dup.drop_duplicates("order_id")
reason = reject_reason(unique, known_customers, known_products)
clean_a = unique[reason.isna()]
rejects_a = unique[reason.notna()].assign(reason=reason[reason.notna()])
print("rows read", len(typ), "| duplicates", len(typ) - len(unique), "| rejects", len(rejects_a), "| clean", len(clean_a))
print("conservation:", len(typ) - (len(typ) - len(unique)) - len(rejects_a) == len(clean_a))
print(rejects_a["reason"].value_counts().to_string())
```
<!--output-->
```text
rows read 19700 | duplicates 1700 | rejects 782 | clean 17218
conservation: True
reason
unknown customer             334
missing quantity             245
zero or negative quantity    203
```

The equation holds: $19{,}700-1{,}700-782=17{,}218$. Each of the 782 rows set aside has a **reason**: nothing disappeared silently.

**Step 4: test.** One test on cases written by hand, and two safeguards on the table produced. The last one compares it with the chapter's complete function.

```python
assert parse_date("03/12/2025") == pd.Timestamp("2025-12-03")
assert parse_date("12-03-2025") == pd.Timestamp("2025-12-03")
assert pd.isna(parse_date("December 3"))
assert clean_a["order_id"].is_unique and (clean_a["quantity"] >= 1).all()
clean_b, rejects_b, stats = etl_orders(raw, known_customers, known_products)
assert clean_a.drop(columns=["_loaded_on", "_file"]).reset_index(drop=True).equals(clean_b.drop(columns="amount").reset_index(drop=True))
print("all tests pass;", stats)
```
<!--output-->
```text
all tests pass; {'raw_rows': 19700, 'after_exact_duplicates': 18000, 'after_unique_key': 18000, 'rejects': 782, 'clean': 17218}
```

> 💡 **Key takeaway.** Removing the 1,700 exact duplicates **also** removes every repeated key: after typing, two rows with the same `order_id` are identical in every column (no order contradicts itself). If this were not the case, we would have to **choose** which one to keep, and say so.

### Application 5.2 — The same transformation in SQL with DuckDB (section 5.1.6)

**Goal.** Write the cleaning rules in SQL, run them where the data is, and **check** that the result is identical to that of pandas.

**Step 1: load the raw data into a staging table.** DuckDB reads a DataFrame directly; we declare the three tables that the rules need.

```python
con = duckdb.connect()
con.register("staging_orders", raw)
con.register("crm", crm[["crm_id"]])
con.register("catalog", catalog[["product_id"]])
print(con.execute("SELECT count(*) AS n_rows, count(DISTINCT order_id) AS orders FROM staging_orders").df().to_string(index=False))
```
<!--output-->
```text
 n_rows  orders
  19700   18000
```

**Step 2: the cleaning query.** It types, deduplicates (`DISTINCT ON`), then applies the business rules. You will recognize, line by line, the rules of the Python function.

```python
con.execute("""
CREATE TABLE clean_sql AS
WITH typed AS (
  SELECT CAST(order_id AS INT) AS order_id,
         CASE WHEN date LIKE '____-__-__' THEN strptime(date, '%Y-%m-%d')
              WHEN date LIKE '__/__/____' THEN strptime(date, '%d/%m/%Y')
              ELSE strptime(date, '%m-%d-%Y') END AS date,
         CAST(customer_id AS INT) AS customer_id, product_id,
         CAST(quantity AS DOUBLE) AS quantity,
         CAST(replace(unit_price, ',', '.') AS DOUBLE) AS unit_price
  FROM staging_orders),
uniques AS (SELECT DISTINCT ON (order_id) * FROM typed)
SELECT *, round(quantity * unit_price, 2) AS amount FROM uniques
WHERE quantity >= 1 AND unit_price > 0
  AND customer_id IN (SELECT crm_id FROM crm) AND product_id IN (SELECT product_id FROM catalog)""")
print(con.execute("SELECT count(*) AS n_rows, round(sum(amount), 2) AS revenue FROM clean_sql").df().to_string(index=False))
```
<!--output-->
```text
 n_rows   revenue
  17218 893243.24
```

**Step 3: compare the two paths.** Porting a transformation from one tool to another is something we **test**: we require equality row by row, not just on the total.

```python
a = con.execute("SELECT * FROM clean_sql ORDER BY order_id").df()
b = clean_b.sort_values("order_id").reset_index(drop=True)
print("same identifiers:", (a["order_id"].to_numpy() == b["order_id"].to_numpy()).all(),
      "| same amounts:", np.allclose(a["amount"].to_numpy(), b["amount"].to_numpy()))
```
<!--output-->
```text
same identifiers: True | same amounts: True
```

**Step 4: a mart in SQL.** The monthly revenue by category, which feeds the owner's dashboard.

```python
con.register("full_catalog", catalog[["product_id", "category"]])
mart = con.execute("""SELECT strftime(date_trunc('month', p.date), '%Y-%m') AS month, c.category, round(sum(p.amount), 2) AS revenue
                      FROM clean_sql p JOIN full_catalog c USING (product_id)
                      GROUP BY 1, 2 ORDER BY 1, 2""").df()
print(mart.head(4).to_string(index=False)); print(len(mart), "rows (12 months × 4 categories); total", round(mart["revenue"].sum(), 2))
```
<!--output-->
```text
  month category  revenue
2025-01        A 18296.46
2025-01        B 18099.45
2025-01        C 20840.94
2025-01        D 18256.75
48 rows (12 months × 4 categories); total 893243.24
```

### Application 5.3 — An idempotent incremental load (section 5.1.7)

**Goal.** Load the clean orders **in batches**, replay a batch after an "incident", and compare the naive append with the merge by key.

**Step 1: three batches by period.**

```python
clean_b["month"] = clean_b["date"].dt.month
batches = {1: clean_b[clean_b["month"] <= 4], 2: clean_b[clean_b["month"].between(5, 8)], 3: clean_b[clean_b["month"] >= 9]}
cols = ["order_id", "date", "customer_id", "product_id", "quantity", "unit_price", "amount"]
print({k: len(v) for k, v in batches.items()}, "total", sum(len(v) for v in batches.values()))
```
<!--output-->
```text
{1: 5611, 2: 5893, 3: 5714} total 17218
```

**Step 2: the merge by key (*upsert*).** The primary key declares uniqueness; `ON CONFLICT … DO UPDATE` updates instead of duplicating.

```python
con.execute("CREATE TABLE target (order_id INT PRIMARY KEY, date TIMESTAMP, customer_id INT, product_id VARCHAR, quantity DOUBLE, unit_price DOUBLE, amount DOUBLE)")
def load(batch):
    con.register("batch", batch[cols])
    con.execute("""INSERT INTO target SELECT * FROM batch ON CONFLICT (order_id) DO UPDATE
                   SET quantity = excluded.quantity, unit_price = excluded.unit_price, amount = excluded.amount""")
    return con.execute("SELECT count(*) FROM target").fetchone()[0]
print("after each batch:", [load(batches[k]) for k in (1, 2, 3)])
print("after replaying batch 2, then batch 3:", load(batches[2]), load(batches[3]))
```
<!--output-->
```text
after each batch: [5611, 11504, 17218]
after replaying batch 2, then batch 3: 17218 17218
```

**Step 3: the same scenario with the naive append.** Without a key, `INSERT` adds everything it is given.

```python
con.execute("CREATE TABLE naive AS SELECT * FROM (SELECT * FROM clean_sql LIMIT 0)")
for k in (1, 2, 2, 3):                                  # batch 2 is replayed
    con.register("batch", batches[k][cols]); con.execute("INSERT INTO naive (order_id, date, customer_id, product_id, quantity, unit_price, amount) SELECT * FROM batch")
print("naive append with replay:", con.execute("SELECT count(*) FROM naive").fetchone()[0], "rows; duplicate keys:",
      con.execute("SELECT count(*) - count(DISTINCT order_id) FROM naive").fetchone()[0])
```
<!--output-->
```text
naive append with replay: 23111 rows; duplicate keys: 5893
```

**Step 4: a correction at the source.** Batch 2 comes back with 50 corrected prices (+3%); the merge must **update** these rows without adding any.

```python
corrected = batches[2].copy()
idx = corrected.sample(50, random_state=1).index
corrected.loc[idx, "unit_price"] = (corrected.loc[idx, "unit_price"] * 1.03).round(2)
corrected["amount"] = (corrected["quantity"] * corrected["unit_price"]).round(2)
before = con.execute("SELECT sum(amount) FROM target").fetchone()[0]
n = load(corrected)
after = con.execute("SELECT sum(amount) FROM target").fetchone()[0]
expected = corrected.loc[idx, "amount"].sum() - batches[2].loc[idx, "amount"].sum()
print("rows:", n, "| change in revenue:", round(after - before, 2), "| expected:", round(expected, 2))
```
<!--output-->
```text
rows: 17218 | change in revenue: 76.53 | expected: 76.53
```

The table still has **17,218** rows, and its revenue changes by **\$76.53**, exactly the sum of the differences on the 50 corrected rows. Replaying batch 2 changes nothing (17,218 rows); with the naive append, the same scenario leaves 5,893 duplicate keys.

### Application 5.4 — Quality rules, score and thresholds (sections 5.2.1 to 5.2.5)

**Goal.** Write the rules as functions, compute the violation rate of each one and a score by dimension, and decide with a grid of thresholds.

**Step 1: rules that return "true if the row is faulty".**

```python
def empty(d, col):                 return d[col].isna()
def out_of_domain(d, col, lo, hi): return d[col].notna() & ~d[col].between(lo, hi)
def repeated(d, col):              return d.duplicated(col)
def orphan(d, col, ref):           return ~d[col].isin(ref)

rules = [("completeness", "date filled in", empty(typ, "date")), ("completeness", "quantity filled in", empty(typ, "quantity")),
         ("completeness", "price filled in", empty(typ, "unit_price")),
         ("validity", "quantity ≥ 1", out_of_domain(typ, "quantity", 1, 1e6)), ("validity", "price in (0, 1,000]", out_of_domain(typ, "unit_price", 0.01, 1000)),
         ("validity", "date in 2025", out_of_domain(typ, "date", pd.Timestamp("2025-01-01"), pd.Timestamp("2025-12-31"))),
         ("uniqueness", "order_id unique", repeated(typ, "order_id")),
         ("consistency", "known customer", orphan(typ, "customer_id", known_customers)), ("consistency", "known product", orphan(typ, "product_id", known_products))]
snapshot = pd.DataFrame([(d, r, int(m.sum()), round(100 * m.mean(), 2)) for d, r, m in rules], columns=["dimension", "rule", "violations", "rate (%)"])
print(snapshot.to_string(index=False))
```
<!--output-->
```text
   dimension                rule  violations  rate (%)
completeness      date filled in           0      0.00
completeness  quantity filled in         286      1.45
completeness     price filled in           0      0.00
    validity        quantity ≥ 1         226      1.15
    validity price in (0, 1,000]           0      0.00
    validity        date in 2025           0      0.00
  uniqueness     order_id unique        1700      8.63
 consistency      known customer         359      1.82
 consistency       known product           0      0.00
```

**Step 2: an overall score and a score by dimension.** A row is compliant if it breaks **no** rule; we combine the violations with a logical "or" (do not add up the rates: one row can break several rules).

```python
viol = np.column_stack([m.to_numpy() for _, _, m in rules]).any(axis=1)
by_dim = {d: round(float(100 * (1 - np.column_stack([m.to_numpy() for dd, _, m in rules if dd == d]).any(axis=1).mean())), 1) for d in dict.fromkeys(d for d, _, _ in rules)}
score = round(float(100 * (1 - viol.mean())), 1)
print("overall score:", score, "|", by_dim)
print("sum of the rates:", round(snapshot["rate (%)"].sum(), 2), "% > rate of rows affected:", round(100 * viol.mean(), 2), "%")
```
<!--output-->
```text
overall score: 87.4 | {'completeness': 98.5, 'validity': 98.9, 'uniqueness': 91.4, 'consistency': 98.2}
sum of the rates: 13.05 % > rate of rows affected: 12.6 %
```

**Step 3: the decision.**

```python
def decision(s):
    return "publish" if s >= 95 else "publish and alert the owner of the source" if s >= 85 else "stop the load"
print(score, "->", decision(score))
month = typ["date"].dt.month
print("rate of faulty rows by month (%):", (pd.Series(viol, index=typ.index).groupby(month).mean() * 100).round(1).tolist())
```
<!--output-->
```text
87.4 -> publish and alert the owner of the source
rate of faulty rows by month (%): [13.0, 13.6, 12.5, 11.7, 13.0, 11.9, 13.0, 13.6, 11.7, 13.4, 11.8, 12.1]
```

**Step 4: the profiling that changes the rule.** Which identifiers hide behind the "unknown customers"?

```python
unknown = typ.loc[orphan(typ, "customer_id", known_customers), "customer_id"]
print(unknown.value_counts().to_string())
without_anonymous = orphan(typ, "customer_id", known_customers | {999999})
print("violations of \"known customer\" when identifier 999999 is accepted:", int(without_anonymous.sum()))
```
<!--output-->
```text
customer_id
999999    359
violations of "known customer" when identifier 999999 is accepted: 0
```

The 359 "unknown customers" are **a single identifier**, 999999, the default value for sales without an account. Once this case is recognized as legitimate, the rule has no violations left: the quality rule encoded a **business decision** that had to be made explicit.

### Application 5.5 — An executable data contract (section 5.2.7)

**Goal.** Write the contract of an export, enforce it when each batch arrives, and separate what **blocks** from what only **alerts**.

**Step 1: the contract and its checker.** The contract says which columns we expect, which ones can never be empty, and the rate of empty values tolerated elsewhere. The checker returns the list of breaches, split into *errors* (we stop) and *warnings* (we notify).

```python
contract = {"columns": ["order_id", "date", "customer_id", "product_id", "quantity", "unit_price"],
            "not_null": ["order_id", "date", "customer_id", "product_id"], "max_empty_rate": {"quantity": 0.02, "unit_price": 0.0}}

def verify(batch, contract):
    errors, warns = [], []
    errors += [f"missing column: {c}" for c in contract["columns"] if c not in batch.columns]
    warns += [f"unexpected column: {c}" for c in batch.columns if c not in contract["columns"]]
    errors += [f"forbidden empties: {c}" for c in contract["not_null"] if c in batch.columns and batch[c].isna().any()]
    errors += [f"too many empties in {c}: {batch[c].isna().mean():.1%}" for c, m in contract["max_empty_rate"].items() if c in batch.columns and batch[c].isna().mean() > m]
    return errors, warns
```

**Step 2: four trial batches.** Today's batch, a batch where a column is renamed, a batch where a column is added, and a batch where a required field is partly empty.

```python
trials = {"today's batch": raw,
          "renamed column": raw.rename(columns={"quantity": "qty"}),
          "added column": raw.assign(channel="Website"),
          "empty customer identifier": raw.assign(customer_id=raw["customer_id"].where(raw.index % 500 != 0))}
for name, batch in trials.items():
    e, w = verify(batch, contract)
    print(f"{name:26s} errors={e} | warnings={w}")
```
<!--output-->
```text
today's batch              errors=[] | warnings=[]
renamed column             errors=['missing column: quantity'] | warnings=['unexpected column: qty']
added column               errors=[] | warnings=['unexpected column: channel']
empty customer identifier  errors=['forbidden empties: customer_id'] | warnings=[]
```

**Step 3: plug it into the load.** Only **errors** stop it; a warning is logged and the load goes on.

```python
def load_if_compliant(batch):
    e, w = verify(batch, contract)
    if e:
        return f"REFUSED ({len(e)} error(s))"
    return f"loaded ({len(w)} warning(s))"
print({name: load_if_compliant(batch) for name, batch in trials.items()})
```
<!--output-->
```text
{"today's batch": 'loaded (0 warning(s))', 'renamed column': 'REFUSED (1 error(s))', 'added column': 'loaded (1 warning(s))', 'empty customer identifier': 'REFUSED (1 error(s))'}
```

An **added** column does not prevent the load (it is ignored and logged); a **missing** column or an **empty** required field stops it. The contract separates what breaks the pipeline from what merely deserves a notice.

### Application 5.6 — Matching the products (sections 5.3.2 to 5.3.4)

**Goal.** For each of the supplier's 40 descriptions, find the right product in the catalog, and measure what **each level** of text preparation is worth.

**Step 1: see the problem.** No common key, but labels that look alike.

```python
truth_p = read_source("truth_products")
right = dict(zip(truth_p["supplier_ref"], truth_p["product_id"]))
print(supplier.merge(truth_p, on="supplier_ref").merge(catalog[["product_id", "label"]], on="product_id")
      [["description", "label"]].head(6).to_string(index=False))
```
<!--output-->
```text
        description           label
 Dish  cotton (lot)  Dish in cotton
         Glass dish   Dish in glass
Dish  ceramic (lot) Dish in ceramic
       Ceramic bowl Bowl in ceramic
        BOWL cotton  Bowl in cotton
   Bowl  wool (lot)    Bowl in wool
```

**Step 2: a search function, with the text preparation as a parameter.**

```python
def best_product(description, prepare, measure=fuzz.ratio):
    scores = [measure(prepare(description), prepare(l)) for l in catalog["label"]]
    k = int(np.argmax(scores))
    return catalog["product_id"][k], scores[k]

def right_answers(prepare, measure=fuzz.ratio):
    return sum(best_product(d, prepare, measure)[0] == right[r] for r, d in zip(supplier["supplier_ref"], supplier["description"]))
levels = {"raw texts": str, "lowercase": lambda s: str(s).lower(), "partial normalization": lambda s: normalize(s, expand=False, sort=False),
          "full normalization": normalize}
print(pd.Series({n: right_answers(p) for n, p in levels.items()}, name="right answers out of 40").to_string())
```
<!--output-->
```text
raw texts                29
lowercase                37
partial normalization    37
full normalization       40
```

**Step 3: compare the measures on raw texts.** Can a "smarter" measure replace normalization?

```python
measures = {"ratio (insertions and deletions)": fuzz.ratio, "token_sort_ratio": fuzz.token_sort_ratio, "token_set_ratio": fuzz.token_set_ratio, "partial_ratio": fuzz.partial_ratio}
print(pd.Series({n: right_answers(str, m) for n, m in measures.items()}, name="right answers out of 40 (raw texts)").to_string())
```
<!--output-->
```text
ratio (insertions and deletions)    29
token_sort_ratio                    28
token_set_ratio                     23
partial_ratio                       18
```

No measure goes from 29 to 40 on the raw texts: `token_sort_ratio` even drops to 28, because **case** still separates "BOWL cotton" from "Bowl in cotton". Preparing the text matters more than the measure: what the raw labels lack is the work of `normalize`, not a cleverer formula.

**Step 4: the price clue.** Is the cost price always between 45% and 65% of the list price? If so, we can rule out incompatible candidates.

```python
tracked = supplier.assign(product_id=supplier["supplier_ref"].map(right)).merge(catalog[["product_id", "list_price"]], on="product_id")
price_ratio = tracked["cost_price"] / tracked["list_price"]
print("cost price / list price: min", round(price_ratio.min(), 3), "| max", round(price_ratio.max(), 3))
```
<!--output-->
```text
cost price / list price: min 0.45 | max 0.647
```

**Step 5: the exact join on the normalized text.** If normalization is enough, no fuzzy measure is needed.

```python
key_cat = catalog.assign(key=catalog["label"].map(normalize))
key_sup = supplier.assign(key=supplier["description"].map(normalize))
joined = key_sup.merge(key_cat[["key", "product_id"]], on="key", how="left")
print("descriptions without a match:", int(joined["product_id"].isna().sum()), "| duplicate catalog keys:", int(key_cat["key"].duplicated().sum()),
      "| right answers:", int((joined["product_id"] == joined["supplier_ref"].map(right)).sum()))
```
<!--output-->
```text
descriptions without a match: 0 | duplicate catalog keys: 0 | right answers: 40
```

A simple **exact join** on the normalized text finds all 40 products, with no duplicate key on the catalog side: here, fuzzy similarity is not needed. The cost price (45% to 65% of the list price) remains a good **safeguard** when two labels are ambiguous.

### Application 5.7 — Matching the customers (sections 5.3.5 to 5.3.7)

**Goal.** Find the duplicates in the CRM with blocking, name similarity and cross-checks, measure precision and recall, route the doubtful cases, then merge.

**Step 1: prepare the working table.** `crm_with_typos` adds the truth (`true_id`) and typos in the last name of 35% of the recent duplicates.

```python
cl, n_typos = crm_with_typos(crm, read_source("truth_customers"))
for c in ["first_name", "last_name", "city"]:
    cl[c + "_n"] = cl[c].map(lambda s: normalize(s, expand=False, sort=False))
n_true = int(cl.groupby("true_id").size().pipe(lambda g: g * (g - 1) // 2).sum())
print(len(cl), "records |", cl["true_id"].nunique(), "people |", n_true, "duplicate pairs |", n_typos, "typos added")
```
<!--output-->
```text
5000 records | 4200 people | 800 duplicate pairs | 288 typos added
```

**Step 2: the cost of blocking.** How many pairs would we have to compare with each key?

```python
def block_pairs(cols):
    g = cl.groupby(cols).size()
    return int((g * (g - 1) // 2).sum())
for name, cols in {"same city": ["city_n"], "first name + city": ["first_name_n", "city_n"], "first name + city + date": ["first_name_n", "city_n", "signup_date"]}.items():
    print(f"{name:26s}{block_pairs(cols):>10,}")
print("all pairs:", f"{len(cl) * (len(cl) - 1) // 2:,}")
```
<!--output-->
```text
same city                  1,041,310
first name + city             53,153
first name + city + date         828
all pairs: 12,497,500
```

**Step 3: compare the names within the blocks, and evaluate.** The narrow blocking keeps only 828 pairs; we score each one with Jaro-Winkler on the last name, then measure at several thresholds.

```python
pairs = candidate_pairs(cl, ["first_name_n", "city_n", "signup_date"])
scores = np.array([JaroWinkler.similarity(cl["last_name_n"][i], cl["last_name_n"][j]) for i, j in pairs])
correct = np.array([cl["true_id"][i] == cl["true_id"][j] for i, j in pairs])
rows = [(th, int((scores >= th).sum()), round(100 * correct[scores >= th].mean(), 1), round(100 * correct[scores >= th].sum() / n_true, 1)) for th in (0.7, 0.8, 0.9, 0.95, 1.0)]
print(pd.DataFrame(rows, columns=["threshold", "pairs merged", "precision (%)", "recall (%)"]).to_string(index=False))
```
<!--output-->
```text
 threshold  pairs merged  precision (%)  recall (%)
      0.70           803           99.6       100.0
      0.80           803           99.6       100.0
      0.90           803           99.6       100.0
      0.95           729           99.7        90.9
      1.00           530           99.6        66.0
```

**Step 4: three zones.** Automatic merge from 0.95 up, review between 0.80 and 0.95, kept apart below.

```python
zones = pd.cut(scores, [-1, 0.80, 0.95, 2], right=False, labels=["kept apart", "review", "automatic merge"])
print(pd.DataFrame({"zone": zones, "true": correct}).groupby("zone", observed=True)["true"].agg(pairs="size", true_duplicates="sum").to_string())
```
<!--output-->
```text
                 pairs  true_duplicates
zone                                   
kept apart          25                0
review              74               73
automatic merge    729              727
```

At the 0.95 threshold, the automatic merge is wrong only twice out of 729; the review concerns 74 pairs. Of the 25 least similar pairs, **none** is a duplicate. The three wrong merges at the 0.80 threshold are people with the same name who signed up on the same day.

**Step 5: the golden record.** We link the merged pairs (connected components of a graph), then keep the oldest record of each group.

```python
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
merges = [(i, j) for (i, j), s in zip(pairs, scores) if s >= 0.80]
m = coo_matrix(([1] * len(merges), ([i for i, _ in merges], [j for _, j in merges])), shape=(len(cl), len(cl)))
cl["group"] = connected_components(m, directed=False)[1]
golden = cl.sort_values("crm_id").groupby("group").first()
print("records:", len(cl), "-> golden records:", len(golden), "| real people:", cl["true_id"].nunique())
```
<!--output-->
```text
records: 5000 -> golden records: 4198 | real people: 4200
```

Five thousand records become 4,198 people, against 4,200 in reality: the two missing records come from the people with the same name who were wrongly merged.

### Application 5.8 — Lineage and pseudonymization (sections 5.4.2 to 5.4.5)

**Goal.** Have the pipeline record its steps, query the resulting graph, then pseudonymize a column and measure how much of it an attacker recovers.

**Step 1: a lineage log.**

```python
log = LineageLog()
log.record("loading", ["orders_export"], ["stg_orders"], len(raw), len(raw))
log.record("typing and deduplication", ["stg_orders"], ["typed_orders"], len(raw), len(unique))
log.record("validation", ["typed_orders", "customers_crm", "product_catalog"], ["clean_orders", "rejected_orders"], len(unique), len(clean_a))
log.record("mart by category", ["clean_orders", "product_catalog"], ["mart_revenue_category"], len(clean_a), 4)
print(log.table().assign(inputs=lambda d: d["inputs"].map(", ".join), outputs=lambda d: d["outputs"].map(", ".join)).to_string(index=False))
```
<!--output-->
```text
                    step                                       inputs                       outputs  rows_in  rows_out
                 loading                                orders_export                    stg_orders    19700     19700
typing and deduplication                                   stg_orders                  typed_orders    19700     18000
              validation typed_orders, customers_crm, product_catalog clean_orders, rejected_orders    18000     17218
        mart by category                clean_orders, product_catalog         mart_revenue_category    17218         4
```

**Step 2: walk up and down the graph.** A single function does the work of the book's `upstream` and `downstream`.

```python
def neighbors(table, steps, direction):
    start, end = ("outputs", "inputs") if direction == "upstream" else ("inputs", "outputs")
    found = set()
    for e in steps:
        if table in e[start]:
            for t in e[end]:
                found |= {t} | neighbors(t, steps, direction)
    return found
print("upstream of mart_revenue_category:", sorted(neighbors("mart_revenue_category", log.steps, "upstream")))
print("downstream of product_catalog:", sorted(neighbors("product_catalog", log.steps, "downstream")))
```
<!--output-->
```text
upstream of mart_revenue_category: ['clean_orders', 'customers_crm', 'orders_export', 'product_catalog', 'stg_orders', 'typed_orders']
downstream of product_catalog: ['clean_orders', 'mart_revenue_category', 'rejected_orders']
```

**Step 3: the bare hash against the secret key.** The attacker knows the format of the addresses (`first.lastN@example.test`) and has the lists of first and last names: 1.6 million candidates.

```python
def fingerprint(v):           return hashlib.sha256(v.lower().encode()).hexdigest()
def pseudonym(v, key):        return hmac.new(key, v.lower().encode(), hashlib.sha256).hexdigest()
emails = crm["email"].str.lower().unique()
first_names, last_names = sorted(set(crm["first_name"].str.lower())), sorted(set(crm["last_name"].str.lower()))
dictionary = {fingerprint(f"{p}.{n}{i}@example.test") for p in first_names for n in last_names for i in range(1, 5001)}
bare = [fingerprint(e) for e in emails]
protected = [pseudonym(e, b"the-shop-secret-key") for e in emails]
print("candidates:", len(dictionary), "| addresses:", len(emails))
print("recovered with the bare hash:", sum(x in dictionary for x in bare), "| with the secret key:", sum(x in dictionary for x in protected))
```
<!--output-->
```text
candidates: 1600000 | addresses: 4200
recovered with the bare hash: 4200 | with the secret key: 0
```

**Step 4: quasi-identifiers.** Even without an email, how many people are **unique** given the attributes we keep?

```python
people = cl.drop_duplicates("true_id").assign(year=lambda d: d["signup_date"].str[:4])
def share_unique(cols):
    return round(float(100 * (people.groupby(cols)["true_id"].transform("size") == 1).mean()), 1)
print({"city + first name": share_unique(["city", "first_name"]), "+ signup year": share_unique(["city", "first_name", "year"]),
       "+ signup date": share_unique(["city", "first_name", "signup_date"])})
```
<!--output-->
```text
{'city + first name': 0.0, '+ signup year': 1.5, '+ signup date': 99.1}
```

With the city and the first name, nobody is unique; with the signup year, 1.5% are; with the **exact date**, 99.1%. Pseudonymizing the email alone therefore does not protect people: the **combination** of attributes re-identifies them.

### Application 5.9 — Collecting from the local site (sections 5.5.3 to 5.5.6)

**Goal.** Read `robots.txt`, extract the catalog from an HTML page, go through a paginated API that refuses one request in seven, and guard against a change of layout. Everything happens on your machine.

**Step 1: start the demo site.** `local_server` runs the server in a thread and closes it at the end of the `with` block.

```python
import requests
from bs4 import BeautifulSoup
from urllib import robotparser
reviews_demo = pd.read_csv("data/reviews.csv").head(400).fillna("")
with local_server(catalog, reviews_demo) as base:
    robots = robotparser.RobotFileParser(base + "/robots.txt"); robots.read()
    print("catalog allowed:", robots.can_fetch("*", base + "/catalog"), "| /private/ allowed:", robots.can_fetch("*", base + "/private/customers"),
          "| delay requested:", robots.crawl_delay("*"), "s")
    print("forced access to /private/customers: code", requests.get(base + "/private/customers", timeout=5).status_code)
```
<!--output-->
```text
catalog allowed: True | /private/ allowed: False | delay requested: 1 s
forced access to /private/customers: code 403
```

**Step 2: scrape the catalog page.**

```python
def extract(html):
    soup = BeautifulSoup(html, "html.parser")
    return pd.DataFrame([{"product_id": d["data-id"], "label": d.select_one(".name").text, "price": float(d.select_one(".price").text.replace("$", ""))}
                         for d in soup.select("div.product")])
with local_server(catalog, reviews_demo) as base:
    page = extract(requests.get(base + "/catalog", timeout=5).text)
print(page.shape, "| identical to the catalog:", bool((page["product_id"] == catalog["product_id"]).all() and np.allclose(page["price"], catalog["list_price"])))
```
<!--output-->
```text
(48, 3) | identical to the catalog: True
```

**Step 3: the paginated API, first without precautions.** The server refuses one request in seven (code 429). How many reviews does the naive collector lose, and does it know?

```python
with local_server(catalog, reviews_demo) as base:
    responses = [requests.get(f"{base}/api/reviews?page={p}&size=25", timeout=5) for p in range(1, 17)]
received = sum(len(r.json()["results"]) for r in responses if r.status_code == 200)
print("codes:", [r.status_code for r in responses])
print("reviews received:", received, "out of", len(reviews_demo))
```
<!--output-->
```text
codes: [200, 200, 200, 200, 200, 200, 429, 200, 200, 200, 200, 200, 200, 429, 200, 200]
reviews received: 350 out of 400
```

**Step 4: the robust collector.** It tries again after a 429, with an increasing wait, and stops after a bounded number of attempts.

```python
def read_page(session, url, attempts=5):
    for k in range(attempts):
        r = session.get(url, timeout=5)
        if r.status_code == 429:
            time.sleep(float(r.headers.get("Retry-After", 0)) + 0.01 * 2 ** k); continue
        r.raise_for_status(); return r.json()
    raise RuntimeError(f"gave up after {attempts} attempts: {url}")

with local_server(catalog, reviews_demo) as base:
    s, collected, page_no = requests.Session(), [], 1
    while page_no:
        response = read_page(s, f"{base}/api/reviews?page={page_no}&size=25")
        collected += response["results"]; page_no = response["next"]
c = pd.DataFrame(collected)
print(len(c), "reviews | unique identifiers:", c["review_id"].nunique(), "| identical to the source:", c["text"].tolist() == reviews_demo["text"].tolist())
```
<!--output-->
```text
400 reviews | unique identifiers: 400 | identical to the source: True
```

**Step 5: the layout changes.** The `div.product` selector no longer finds anything in `/catalog-v2`; a volume check detects it.

```python
with local_server(catalog, reviews_demo) as base:
    v2 = requests.get(base + "/catalog-v2", timeout=5).text
found = len(extract(v2))
print("products found in the new page:", found, "| article[id] finds:", len(BeautifulSoup(v2, "html.parser").select("article[id]")))
print("volume check:", "OK" if found >= 40 else "ALERT: empty or truncated result, load stopped")
```
<!--output-->
```text
products found in the new page: 0 | article[id] finds: 48
volume check: ALERT: empty or truncated result, load stopped
```

## Exercises

The exercises are ordered by difficulty (⭐ direct calculation, ⭐⭐ reasoning, ⭐⭐⭐ synthesis or experiment). Try them **by hand first**; the solutions follow.

### Exercise 5.1 ⭐ — The conservation equation (sections 5.1.3 and 5.1.4)

A pipeline reads **12,400** rows. It sets aside **1,100** duplicates, rejects **4%** of the remaining rows, and loads the rest.

(a) How many rows are rejected? How many are loaded?
(b) Write the conservation equation and check it.
(c) The next day, it reads 12,600 rows, sets aside 1,150 duplicates, rejects 600 rows and loads 10,850. The alert threshold is a reject rate of 5% **of the remaining rows**. What should the pipeline do?

### Exercise 5.2 ⭐⭐ — Idempotent or not? (section 5.1.7)

For each operation, say whether it is **idempotent** (running it again gives the same result as a single run) and, if not, how to fix it.

(a) `INSERT INTO sales SELECT * FROM batch` into a table without a key.
(b) `INSERT … ON CONFLICT (id) DO UPDATE SET amount = excluded.amount`.
(c) `DELETE FROM sales WHERE batch = 7` followed by the insertion of batch 7.
(d) `UPDATE stock SET quantity = quantity - 3`.
(e) Writing the file `sales_2025-12-31.parquet`, overwriting the previous one if it exists.
(f) Adding a line "load finished" at the end of a log file.

### Exercise 5.3 ⭐⭐⭐ — The watermark that loses rows (section 5.1.7)

Each order of the first three months of 2025 reaches the warehouse with a **delay**: 90% arrive the same day, 10% between 1 and 30 days later (seed 0). Every night, from January 1 to April 30, a pipeline loads the new rows. Compare two methods: **A**, load the rows whose order date is later than the latest date already loaded (the watermark); **B**, load the rows that arrived since the previous night. How many rows does each method lose?

### Exercise 5.4 ⭐ — Which dimension? (section 5.2.2)

Assign each defect to a dimension of quality (completeness, validity, uniqueness, consistency, accuracy, freshness).

(a) The "phone" field is empty for 18% of the customers.
(b) An order is dated February 31.
(c) The same customer appears under two numbers.
(d) On Monday, the sales dashboard shows last Thursday's figures.
(e) An order refers to a product that does not exist in the catalog.
(f) A product is sold for \$12 although its cost price is \$15.

### Exercise 5.5 ⭐⭐ — A score without the wrong formula (section 5.2.4)

On 10,000 rows, we measure: 300 empty values (completeness), 150 values outside the domain (validity), 500 duplicates (uniqueness) and 50 orphan references (consistency). One hundred rows combine a duplicate **and** an empty value.

(a) How many rows are faulty? What is the overall score?
(b) What does the book's grid decide (≥ 95% publish; 85 to 95% publish and alert; < 85% stop)?
(c) If we did not know the overlap, between which bounds could the score lie?

### Exercise 5.6 ⭐⭐ — A statistical rule and its threshold (section 5.2.6)

We want to flag, as a warning, the prices that are "unlikely for their product": those that exceed **k times the median** price of that product. (a) How many rows are flagged for k = 3, 4, 5 and 8? (b) How should we choose k? (c) Are the flagged rows spread evenly across the product categories?

### Exercise 5.7 ⭐ — Levenshtein by hand (section 5.3.3)

(a) What is the Levenshtein distance between "kitten" and "sitting"? Give a sequence of operations.
(b) What is the normalized similarity $1-d/\max(|a|,|b|)$ between "sophie" and "sofie"?
(c) "John Dawson" and "Dawson John" refer to the same person, but their Levenshtein distance is high. Which treatment from the book solves the problem?

### Exercise 5.8 ⭐⭐ — Precision, recall, costs (section 5.3.6)

A database contains **100** true duplicate pairs. Depending on the similarity threshold:

| Threshold | Pairs merged | Of which true |
|---|---|---|
| 0.95 | 60 | 59 |
| 0.80 | 130 | 95 |
| 0.60 | 400 | 100 |

(a) Compute precision, recall and F1 for each threshold.
(b) A wrong merge costs **10** (two people melted into one, hard to undo) and a duplicate left in place costs **1**. Which threshold minimizes the total cost?
(c) What if both errors cost 1?

### Exercise 5.9 ⭐⭐⭐ — Choosing a blocking key (section 5.3.5)

A blocking key must be **economical** (few pairs) and **safe** (it does not separate true duplicates). On the table `cl` of application 5.7 (with its typos), evaluate five keys: the city; the first name and the city; the first name and the signup date; the first three letters of the last name and the city; the signup date alone. For each one, give the number of pairs to compare and the share of the 800 true pairs that it keeps (the **pair completeness**). Then add typos to the **first name** (the first letter missing, for 35% of the recent duplicates): what happens to the completeness of the key "first name + signup date"? Propose a **multiple blocking** (the union of two keys) and evaluate it.

### Exercise 5.10 ⭐ — k-anonymity by hand (section 5.4.5)

Eight people, with their city and year of birth: 1 (A, 1990), 2 (A, 1990), 3 (A, 1991), 4 (B, 1990), 5 (B, 1991), 6 (B, 1991), 7 (B, 1992), 8 (C, 1990). Cities A and C are in the North region, B in the South region.

(a) What is the *k* of the table if we keep only the city?
(b) With the city and the year of birth: what is *k*, and what share of the people is unique?
(c) Propose a generalization that gives **k ≥ 4**.

### Exercise 5.11 ⭐⭐ — Does a public salt protect? (section 5.4.5)

We replace the email with `sha256(salt + email)`, with a salt that is **the same for every row and published** in the documentation of the dataset. An attacker has the same dictionary of 1.6 million candidates as in application 5.8. (a) How many addresses do they recover? (b) What distinguishes this salt from a secret key? (c) What would have to change for the attack to fail?

### Exercise 5.12 ⭐⭐ — An extractor that survives a change of page (sections 5.5.4 to 5.5.6)

(a) By hand: a collector tries a request at most 5 times, waiting 1, 2, 4, then 8 seconds between two attempts. What is the total wait in the worst case?
(b) The server refuses one request in seven. To collect 16 pages, how many requests are sent in total?
(c) Write a function `extract_any(html)` that returns the same table for both layouts (`/catalog` and `/catalog-v2`), and check that it finds the 48 products with their prices.

## Solutions

### Solution 5.1

(a) Remaining rows: $12{,}400-1{,}100=11{,}300$. Rejects: $0.04\times11{,}300=452$. Rows loaded: $11{,}300-452=10{,}848$.

(b) Inputs − duplicates − rejects = outputs: $12{,}400-1{,}100-452=10{,}848$. ✔

(c) Remaining rows: $12{,}600-1{,}150=11{,}450$. Reject rate: $600/11{,}450\approx5.24\%$, above the 5% threshold. The pipeline **stops the load** and warns a human: the day before, the rate was 4%, and this jump is the sign of an incident at the source. (The equation still holds: $12{,}600-1{,}150-600=10{,}850$; a conservation equation that holds is **not** proof of quality, only proof that nothing was lost.)

### Solution 5.2

(a) **Not idempotent**: each rerun adds the rows once more. Fix: declare a key and merge (*upsert*).
(b) **Idempotent**: a second run writes the same values on the same keys.
(c) **Idempotent**: we replace the whole batch with itself. This holds provided the deletion and the insertion happen in **a single transaction**: otherwise a failure between the two loses the batch.
(d) **Not idempotent**: each rerun removes 3 units. Fix: write an **absolute value** (`SET quantity = <value computed from the batch>`), not an increment.
(e) **Idempotent**: the name depends on the business date, and overwriting gives the same file.
(f) **Not idempotent**: the line is added at each run. For a log this is intended (we keep the history), but then we must **not read it as a state**.

### Solution 5.3

We simulate the delays, then play 120 nights with each method.

```python
typ_q1 = clean_b[clean_b["month"] <= 3].copy()
rng = np.random.default_rng(0)
delay = np.where(rng.random(len(typ_q1)) < 0.10, rng.integers(1, 31, len(typ_q1)), 0)
typ_q1["arrival"] = typ_q1["date"] + pd.to_timedelta(delay, unit="D")

watermark, loaded_a, loaded_b = pd.Timestamp("2024-12-31"), set(), set()
for night in pd.date_range("2025-01-01", "2025-04-30"):
    available = typ_q1[typ_q1["arrival"] <= night]                                  # what has reached the warehouse
    new_a = available[available["date"] > watermark]                                # A: filter on the business date
    new_b = available[available["arrival"] > night - pd.Timedelta(days=1)]          # B: filter on the arrival date
    loaded_a |= set(new_a["order_id"]); loaded_b |= set(new_b["order_id"])
    watermark = max(watermark, new_a["date"].max() if len(new_a) else watermark)
print("rows to load:", len(typ_q1), "| late:", int((delay > 0).sum()), "| lost by A:", len(typ_q1) - len(loaded_a), "| lost by B:", len(typ_q1) - len(loaded_b))
```
<!--output-->
```text
rows to load: 4210 | late: 438 | lost by A: 438 | lost by B: 0
```

Method A **loses 438 rows out of 4,210** (10.4%), that is, **every** late row, even those that are only one day late: each night, the orders that arrived on time push the watermark up to the current day, and whatever arrives later with an earlier date is never read. Method B loses nothing, because the arrival date **always increases**: a row cannot arrive "before" the previous night. The price to pay is storing this technical date, but we get it for free with the loading metadata (`_loaded_on`).

### Solution 5.4

(a) **Completeness**: an expected value is absent.
(b) **Validity**: the date does not belong to the domain of possible dates.
(c) **Uniqueness**: one real thing is represented twice (one customer, two numbers).
(d) **Freshness**: the data is too old for its intended use.
(e) **Consistency**: a reference does not find its target between two sources.
(f) **Accuracy** (or business consistency): the value contradicts a trusted cross-check (the cost price exceeds the selling price). We can only detect it by comparing it with a **reference**.

### Solution 5.5

(a) Distinct faulty rows: $300+150+500+50-100=900$ (we subtract the 100 rows counted twice). Score: $1-900/10{,}000=91\%$.

(b) 91% is between 85% and 95%: we **publish and alert** the owner of the source.

(c) Without knowing the overlap, the number of faulty rows is at least $\max(300,150,500,50)=500$ (if all the other violations fall on the duplicates) and at most $300+150+500+50=1{,}000$ (no overlap). The score is therefore **between 90% and 95%**: the decision remains "publish and alert", unless the result lands exactly on 95%. This is why we compute the logical "or" row by row instead of adding up the rates.

### Solution 5.6

```python
median = typ.groupby("product_id")["unit_price"].transform("median")
for k in (3, 4, 5, 8):
    print(f"k = {k}: {int((typ['unit_price'] > k * median).sum())} rows flagged")
by_cat = typ[typ["unit_price"] > 5 * median].merge(catalog[["product_id", "category"]], on="product_id")["category"].value_counts()
print("breakdown by category for k = 5:", by_cat.to_dict())
```
<!--output-->
```text
k = 3: 660 rows flagged
k = 4: 186 rows flagged
k = 5: 57 rows flagged
k = 8: 7 rows flagged
breakdown by category for k = 5: {'D': 16, 'A': 15, 'B': 14, 'C': 12}
```

(a) The number of flagged rows collapses as k increases: 660 for k = 3, 186 for k = 4, 57 for k = 5, 7 for k = 8.
(b) The right k is the one that flags a **number of rows a human can review** while letting normal variations through: with k = 3, 660 rows (3.4%) swamp the review; with k = 8, only seven rows are flagged and doubtful prices slip through. **k = 5** (57 rows, 0.3%) is a good compromise; a sample checked by hand (20 flagged rows) tells whether we are catching errors or just unusual but genuine prices.
(c) The rows flagged for k = 5 are spread almost evenly across the categories (D: 16, A: 15, B: 14, C: 12): the rule does not target one category in particular. If they had been concentrated in one of them, we would have suspected a natural spread in its prices, and refined the rule **by category**.

### Solution 5.7

(a) The distance is **3**: *kitten* → *sitten* (replace k with s) → *sittin* (replace e with i) → *sitting* (insert g).
(b) *sophie* → *sofie* takes 2 operations (replace p with f, delete h): $d=2$, maximum length 6, similarity $1-2/6\approx0.667$.
(c) **Token-based comparison** (*token sort*), or the normalization that **sorts the words**, makes the order irrelevant.

```python
print(Levenshtein.distance("kitten", "sitting"), Levenshtein.distance("sophie", "sofie"),
      round(Levenshtein.normalized_similarity("sophie", "sofie"), 3), "|", round(fuzz.ratio("John Dawson", "Dawson John")),
      round(fuzz.token_sort_ratio("John Dawson", "Dawson John")))
```
<!--output-->
```text
3 2 0.667 | 55 100
```

The first two numbers confirm the distances (3 and 2), then comes the similarity 0.667. To the right of the bar, the similarity ratio (as a percentage) is **55** for "John Dawson" against "Dawson John" and **100** once the words are sorted.

### Solution 5.8

(a)

| Threshold | Precision | Recall | F1 |
|---|---|---|---|
| 0.95 | $59/60=0.983$ | $59/100=0.59$ | $0.738$ |
| 0.80 | $95/130=0.731$ | $95/100=0.95$ | $0.826$ |
| 0.60 | $100/400=0.25$ | $100/100=1$ | $0.4$ |

(b) Cost = $10\times$ wrong merges + $1\times$ duplicates left. Threshold 0.95: $10\times1+41=51$. Threshold 0.80: $10\times35+5=355$. Threshold 0.60: $10\times300+0=3{,}000$. **The 0.95 threshold** wins clearly: when a wrong merge is expensive, we demand high precision and send the rest to the **review queue**.

(c) With equal costs: 0.95 → $1+41=42$; 0.80 → $35+5=40$; 0.60 → $300$. **The 0.80 threshold** becomes the best, by a small margin. The threshold is always chosen from the costs, not from precision alone or F1 alone.

### Solution 5.9

```python
true_pairs = {frozenset(p) for p in candidate_pairs(cl, ["true_id"])}
cl["last3"] = cl["last_name_n"].str[:3]
def evaluate(d, cols):
    P = {frozenset(p) for p in candidate_pairs(d, cols)}
    return len(P), round(100 * len(P & true_pairs) / len(true_pairs), 1)
keys = {"city": ["city_n"], "first name + city": ["first_name_n", "city_n"], "first name + date": ["first_name_n", "signup_date"],
        "3 letters of last name + city": ["last3", "city_n"], "date alone": ["signup_date"]}
print(pd.DataFrame([(n, *evaluate(cl, c)) for n, c in keys.items()], columns=["key", "pairs", "pair completeness (%)"]).to_string(index=False))
```
<!--output-->
```text
                          key   pairs  pair completeness (%)
                         city 1041310                  100.0
            first name + city   53153                  100.0
            first name + date    1227                  100.0
3 letters of last name + city   61329                   79.9
                   date alone    9595                  100.0
```

**Pair completeness** is the recall of the blocking: a pair that is not in the same block will **never be compared**, however careful the score. Four keys keep all 800 true pairs, but at very different costs: "first name + date" requires 1,227 pairs, "date alone" nearly 9,600, "city" more than a million. The key "three letters of the last name + city" is **not very safe**: it loses 20.1% of the true pairs, because the typo in the last name often hits one of the first three letters.

Now let us add typos to the first name of the recent duplicates, and compare two single keys with their union.

```python
rng = np.random.default_rng(7)
cl2 = cl.copy()
hit = cl2.index[(cl2["crm_id"] > 4200) & (rng.random(len(cl2)) < 0.35)]
cl2.loc[hit, "first_name_n"] = cl2.loc[hit, "first_name_n"].str[1:]                     # first letter missing
only_a, only_b = ["first_name_n", "signup_date"], ["last3", "signup_date"]
union = {frozenset(p) for c in (only_a, only_b) for p in candidate_pairs(cl2, c)}
print("first name + date:", evaluate(cl2, only_a), "| 3 letters of last name + date:", evaluate(cl2, only_b))
print("union of the two keys:", len(union), "pairs,", round(100 * len(union & true_pairs) / len(true_pairs), 1), "% of the true pairs")
```
<!--output-->
```text
first name + date: (881, 61.5) | 3 letters of last name + date: (1181, 79.9)
union of the two keys: 1634 pairs, 92.0 % of the true pairs
```

"First name + date", safe until now, keeps only **61.5%** of the true pairs; "3 letters of last name + date" keeps **79.9%** of them. Each key fails on **different** typos (the first name for one, the last name for the other), so their **union** rises to **92.0%** with 1,634 pairs to compare. It does not find the duplicates that have a typo in the first name **and** in the first three letters of the last name: multiple blocking reduces the risk, it does not remove it.

### Solution 5.10

(a) Groups: A = {1, 2, 3} (3 people), B = {4, 5, 6, 7} (4), C = {8} (1). The smallest group has 1 person: **k = 1** (person 8 is unique).

(b) Groups (city, year): (A, 1990) = 2, (A, 1991) = 1, (B, 1990) = 1, (B, 1991) = 2, (B, 1992) = 1, (C, 1990) = 1. **k = 1**, and people 3, 4, 7 and 8 are unique: **4 out of 8, or 50%**.

(c) We generalize: the city becomes the **region**, the year becomes the **decade** (all the years in the 1990s merge). Groups: North = {1, 2, 3, 8} (4 people), South = {4, 5, 6, 7} (4). So **k = 4**. The price is a loss of precision: we no longer know the city or the exact year.

### Solution 5.11

```python
public_salt = "salt-published-in-the-documentation:"
salted = {hashlib.sha256((public_salt + e).encode()).hexdigest() for e in emails}
salted_dictionary = {hashlib.sha256((public_salt + f"{p}.{n}{i}@example.test").encode()).hexdigest() for p in first_names for n in last_names for i in range(1, 5001)}
print("addresses recovered with the public salt:", len(salted & salted_dictionary), "out of", len(salted))
```
<!--output-->
```text
addresses recovered with the public salt: 4200 out of 4200
```

(a) The attacker **recovers every address**: all they have to do is recompute their dictionary with the known salt. A public salt has a single merit, defeating **generic** precomputed tables (the ones found online); it does not stop a targeted attack.
(b) A **secret key** is known only to the organization: without it, the attacker cannot precompute anything, and each attempt would require access to the system. It is the **secret** that protects, not the function.
(c) Use an **HMAC with a secret key** (as in application 5.8), kept **outside the dataset** and renewed if it leaks. And, for data to be shared, first ask whether the identifier is **necessary** at all (data minimization).

### Solution 5.12

(a) The waits happen **between** two attempts: 1 + 2 + 4 + 8 = **15 seconds** in the worst case (5 attempts, 4 pauses).

(b) One request in seven is refused: requests number 7 and 14 are, and request 21 is never reached. To get 16 pages, we need **16 + 2 = 18 requests**.

(c)

```python
def extract_any(html):
    soup = BeautifulSoup(html, "html.parser")
    if soup.select("div.product"):                                                  # original layout
        rows = [(d["data-id"], float(d.select_one(".price").text.replace("$", ""))) for d in soup.select("div.product")]
    else:                                                                           # new layout
        rows = [(a["id"], float(a.select_one("b").text)) for a in soup.select("article[id]")]
    return pd.DataFrame(rows, columns=["product_id", "price"])

with local_server(catalog, reviews_demo) as base:
    v1, v2 = (extract_any(requests.get(base + p, timeout=5).text) for p in ("/catalog", "/catalog-v2"))
for name, t in (("v1", v1), ("v2", v2)):
    print(name, len(t), "products | prices identical to the catalog:", bool((t["product_id"] == catalog["product_id"]).all() and np.allclose(t["price"], catalog["list_price"])))
```
<!--output-->
```text
v1 48 products | prices identical to the catalog: True
v2 48 products | prices identical to the catalog: True
```

Two layouts, a single function: the **identifiers** (`data-id`, `id`) are the same in both, and they are what we rely on, rather than style classes, which change more often. And the volume check (at least 40 products) remains essential: the day a **third** layout arrives, the function returns an empty table, and it is the check that raises the alert.

```python
import shutil
shutil.rmtree(TMP, ignore_errors=True)
```


---

# Chapter 6: Cloud Platforms — exercises and applications

> 🧭 This workbook chapter goes with chapter 6 of the book (cloud: economics, services, costs, security, choice). Like the chapter, it is **optional**. The **applications** take up the book's small models in code, so that you can redo them with **your** prices; the **exercises** are solved at the end.

> ⚠️ **All the prices, latencies and availability levels in this workbook are invented**, for illustration, and no account with a provider was used. They are there to practice setting up a calculation, not to budget a real project: prices are to be checked with the provider.

## Setup

All the calculations in this workbook chapter rest on a few parameters, gathered here so that you can change them in one place. Amounts are in dollars.

```python
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

pd.set_option("display.width", 200)

P = dict(
    server_price=6000.0, years=4, running_year=1200.0,  # purchased server, depreciation, yearly running costs
    vm_od=0.40, vm_res=0.25, vm_spot=0.12,              # $/h: on demand, reserved (billed for the whole month), spot
    unit_site=0.030, unit_od=0.050,                     # $ per unit of compute and per hour: on premises, cloud
    hours_year=8760, hours_month=730,
)
print("parameters defined")
```
<!--output-->
```text
parameters defined
```

## Applications

### Application 6.1 — Capex or opex? (section 6.1.1)

**Question.** From what utilization rate does a purchased server cost less, per **useful** hour, than a rented machine?

The server costs its purchase price spread over the depreciation period, plus the yearly running costs; this cost is **fixed**, whether the server is used or not. Divided by the hours **used**, it rises when utilization falls.

```python
def site_hour_cost(rate):
    """Cost of the purchased server per useful hour, given the utilization rate (0 < rate <= 1)."""
    per_year = P["server_price"] / P["years"] + P["running_year"]
    return per_year / (P["hours_year"] * rate)

rate = np.array([0.2, 0.4, 0.6, 0.771, 0.9, 1.0])
tab = pd.DataFrame({"utilization rate": rate, "server ($/useful h)": site_hour_cost(rate), "cloud ($/h)": P["vm_od"]})
tab["cheaper"] = np.where(tab["server ($/useful h)"] < P["vm_od"], "server", "cloud")
print(tab.round(3).to_string(index=False))
print("threshold:", round(site_hour_cost(1.0) / P["vm_od"], 3))
```
<!--output-->
```text
 utilization rate  server ($/useful h)  cloud ($/h) cheaper
            0.200                1.541          0.4   cloud
            0.400                0.771          0.4   cloud
            0.600                0.514          0.4   cloud
            0.771                0.400          0.4  server
            0.900                0.342          0.4  server
            1.000                0.308          0.4  server
threshold: 0.771
```

**Your turn.** (1) Redo the calculation with a \$9,000 server depreciated over 5 years. (2) Vary the cloud price between \$0.25 and \$0.60 an hour and plot the threshold against this price. (3) What happens to the threshold if the yearly running costs double? Which assumption **left out** of this model could overturn the conclusion?

### Application 6.2 — Sizing, and what elasticity changes (section 6.1.2)

**Question.** With a demand that varies with the hour, the week and the season, how much do three ways of equipping yourself cost?

We simulate a year hour by hour: a daily cycle, a dip on weekends, an end-of-year peak and multiplicative noise.

```python
rng = np.random.default_rng(6201)
h = np.arange(P["hours_year"])
daily = (1 + 0.4 * np.sin(2 * np.pi * (h % 24 - 14) / 24)) * np.where((h // 24) % 7 >= 5, 0.8, 1.0)
season = np.where(h >= P["hours_year"] * 11 / 12, 2.0, 1.0)         # December
dem = 40 * daily * season * rng.lognormal(0, 0.10, h.size)          # units of compute requested

cap_peak, cap_p95 = dem.max(), np.percentile(dem, 95)
costs = {
    "on premises, capacity at the peak": cap_peak * P["unit_site"] * P["hours_year"],
    "on premises, 95th percentile": cap_p95 * P["unit_site"] * P["hours_year"],
    "elastic cloud": dem.sum() * P["unit_od"],
}
print(f"demand: mean {dem.mean():.1f}, 95th percentile {cap_p95:.1f}, peak {cap_peak:.1f}")
for k, v in costs.items():
    print(f"{k:36s} {f'${v:,.0f}':>10s}")
print(f"hours underserved with the 95th percentile: {np.mean(dem > cap_p95):.1%}")
```
<!--output-->
```text
demand: mean 41.1, 95th percentile 68.0, peak 139.4
on premises, capacity at the peak       $36,642
on premises, 95th percentile            $17,881
elastic cloud                           $17,991
hours underserved with the 95th percentile: 5.0%
```

**Your turn.** (1) Compute the peak-to-mean ratio; from what ratio does the elastic cloud become cheaper than on premises sized for the peak? (2) Remove the December peak: what happens to the gap? (3) How much **lost revenue** does an underserved hour cost, and from what price does this change the choice of the 95th percentile?

### Application 6.3 — Availability of an architecture (section 6.1.4)

**Question.** What yearly downtime should we expect from a service whose components are in series, with or without redundancy?

There are three rules. Components **in series** (all of them needed): **multiply** the availabilities. Components **in parallel** (one is enough): $1-(1-a)^n$. With an **imperfect** failover that succeeds with probability $f$: $a^2 + 2a(1-a)f$ for two copies.

```python
MIN_YEAR = 365 * 24 * 60

def series(*a):
    return float(np.prod(a))

def pair(a, f=1.0):
    return a * a + 2 * a * (1 - a) * f

def minutes(avail):
    return (1 - avail) * MIN_YEAR

designs = {
    "A: one of each": series(0.999, 0.9995, 0.995),
    "B: database doubled, perfect failover": series(0.999, 0.9995, pair(0.995)),
    "C: database doubled, failover at 90%": series(0.999, 0.9995, pair(0.995, 0.9)),
    "D: everything doubled, perfect failover": series(pair(0.999), pair(0.9995), pair(0.995)),
}
print(pd.DataFrame({"architecture": list(designs), "availability": [f"{v:.4%}" for v in designs.values()], "minutes down per year": [round(minutes(v)) for v in designs.values()]}).to_string(index=False))
```
<!--output-->
```text
                           architecture availability  minutes down per year
                         A: one of each     99.3508%                   3412
  B: database doubled, perfect failover     99.8476%                    801
   C: database doubled, failover at 90%     99.7482%                   1323
D: everything doubled, perfect failover     99.9974%                     14
```

**Your turn.** (1) Which architecture meets a target of 99.9% (about 526 minutes of downtime a year)? (2) Is there a failover probability $f$ that would let architecture C reach 99.9%? (Search by scanning values, then explain the ceiling.) (3) Why does section 6.1.4 insist on "the weakest link"?

### Application 6.4 — Autoscaling simulator (section 6.2.1)

**Question.** How much do we have to pay, and how many requests wait, depending on the **startup delay** of an instance?

Take a day of 1,440 minutes with a spike around 7 p.m. Every minute, the policy orders enough instances to absorb 1.2 times the arrivals of the previous minute; they are available only after the startup delay. Each instance handles 25 requests per minute; whatever is not handled waits.

```python
rng = np.random.default_rng(6204)
t = np.arange(1440)
lam = 40 + 700 * np.exp(-((t - 1140) / 25) ** 2)                 # expected requests per minute
arr = rng.poisson(lam)

def simulate(delay, margin=1.2, cap=25, floor=2):
    target = np.maximum(floor, np.ceil(margin * np.r_[arr[0], arr[:-1]] / cap)).astype(int)
    active = np.r_[np.full(delay, floor), target[:len(t) - delay]]   # same delay when scaling up and down
    queue, waiting = 0.0, []
    for k in range(len(t)):
        queue = max(0.0, queue + arr[k] - cap * active[k])
        waiting.append(queue)
    return active, np.array(waiting)

rows = []
for delay in [0, 1, 5, 10]:
    act, wai = simulate(delay)
    rows.append({"delay (min)": delay, "instance-hours": act.sum() / 60, "cost ($)": act.sum() / 60 * P["vm_od"],
                 "minutes with a queue": int((wai > 0).sum()), "longest queue (requests)": int(wai.max())})
print(pd.DataFrame(rows).round(1).to_string(index=False))
```
<!--output-->
```text
 delay (min)  instance-hours  cost ($)  minutes with a queue  longest queue (requests)
           0            82.8      33.1                    42                        15
           1            82.8      33.1                    38                        15
           5            82.7      33.1                    89                      1236
          10            82.7      33.1                    90                      4558
```

**Your turn.** (1) What is the cost of a **static** policy at the peak (the number of instances needed in the busiest minute)? (2) Vary the margin (1.0, 1.2, 1.5): how do you trade off cost against the queue? (3) Replace the scale-up delay with a longer **scale-down** delay (cooldown): what is the effect on cost?

### Application 6.5 — Which storage tier? (section 6.2.2)

**Question.** Depending on the share of the data read back each month, which tier (hot, cold, archive) is the cheapest, and where are the thresholds?

```python
GB = 10_000
rates = {"hot": (0.023, 0.0), "cold": (0.012, 0.010), "archive": (0.002, 0.030)}   # ($/GB-month stored, $/GB retrieved)

def cost(tier, share):
    storage, retrieval = rates[tier]
    return GB * storage + GB * share * retrieval

shares = np.linspace(0, 1, 101)
best = [min(rates, key=lambda k: cost(k, p)) for p in shares]
changes = [(round(float(shares[i]), 2), best[i]) for i in range(len(shares)) if i == 0 or best[i] != best[i - 1]]
print("cheapest tier by share read:", changes)
for p in [0.01, 0.10, 0.50, 1.0]:
    print(p, {k: round(cost(k, p)) for k in rates})
```
<!--output-->
```text
cheapest tier by share read: [(0.0, 'archive'), (0.5, 'cold')]
0.01 {'hot': 230, 'cold': 121, 'archive': 23}
0.1 {'hot': 230, 'cold': 130, 'archive': 50}
0.5 {'hot': 230, 'cold': 170, 'archive': 170}
1.0 {'hot': 230, 'cold': 220, 'archive': 320}
```

**Your turn.** (1) Find the two thresholds by hand (archive versus cold, cold versus hot). (2) Add a **minimum storage duration** of 90 days for the archive, billed as 3 months of storage if you delete earlier: for data kept 30 days, what happens to the ranking? (3) Suggest an automatic transition rule ("after N days without a read…") for a set of logs that are read less and less as they age.

### Application 6.6 — Auditing an access policy (section 6.3.4)

**Question.** Can we automatically score the **severity** of an access policy, in the book's generic format?

We give points for each flaw: principal open to everyone (3), wildcard action (2), resource "all" (2), no condition (1), right to write or delete granted to a group that is not an administrator (1).

```python
WRITE = ("Write", "Delete", "*")

def severity(policy):
    points = []
    for r in policy["Statement"]:
        actions = [r["Action"]] if isinstance(r["Action"], str) else r["Action"]
        if r.get("Principal") == "*":
            points.append(("principal open to everyone", 3))
        if any(a.endswith("*") for a in actions):
            points.append(("wildcard action", 2))
        if r["Resource"] == "*":
            points.append(("resource: all", 2))
        if not r.get("Condition"):
            points.append(("no condition", 1))
        if r.get("Principal") != {"Group": "admin"} and any(a.endswith(WRITE) for a in actions):
            points.append(("write access outside administration", 1))
    return points

policies = {
    "P1 public read": {"Statement": [{"Principal": "*", "Action": "storage:Read", "Resource": "bucket/public/*"}]},
    "P2 everything for developers": {"Statement": [{"Principal": {"Group": "dev"}, "Action": "storage:*", "Resource": "*"}]},
    "P3 targeted, encrypted write": {"Statement": [{"Principal": {"Group": "dev"}, "Action": ["storage:Write"], "Resource": "bucket/dev/*", "Condition": {"EncryptedConnection": True}}]},
    "P4 analysts read": {"Statement": [{"Principal": {"Group": "analysts"}, "Action": ["storage:Read"], "Resource": "bucket/sales/*", "Condition": {"EncryptedConnection": True}}]},
}
for name, p in policies.items():
    pts = severity(p)
    print(f"{name:32s} score {sum(v for _, v in pts)}  {[d for d, _ in pts]}")
```
<!--output-->
```text
P1 public read                   score 4  ['principal open to everyone', 'no condition']
P2 everything for developers     score 6  ['wildcard action', 'resource: all', 'no condition', 'write access outside administration']
P3 targeted, encrypted write     score 1  ['write access outside administration']
P4 analysts read                 score 0  []
```

**Your turn.** (1) Rank the four policies from most to least dangerous, and check that the output agrees with your judgment. (2) Is policy P1 necessarily a flaw? In which case is it legitimate? (3) Fix P2 so that its score drops to 0 or 1 while still leaving the developers a way to work.

### Application 6.7 — Comparing purchase options (section 6.3.1)

**Question.** For a load made of a permanent base and a peak, which strategy is the cheapest, and how does this depend on the **duration of the peak**?

```python
def strategies(base, extra, h_extra, vm_res=None):
    res = P["vm_res"] if vm_res is None else vm_res
    base_cost = base * res * P["hours_month"]
    peak = extra * h_extra
    return {
        "all on demand": (base * P["hours_month"] + peak) * P["vm_od"],
        "all reserved at the peak": (base + extra) * res * P["hours_month"],
        "reserved base + peak on demand": base_cost + peak * P["vm_od"],
        "reserved base + peak on spot": base_cost + peak * P["vm_spot"] * 1.15,
    }

rows = []
for he in [0, 50, 146, 300, 500, 730]:
    c = strategies(10, 20, he)
    rows.append({"peak hours": he, **{k: round(v) for k, v in c.items()}, "cheapest": min(c, key=c.get)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
 peak hours  all on demand  all reserved at the peak  reserved base + peak on demand  reserved base + peak on spot                       cheapest
          0           2920                      5475                            1825                          1825 reserved base + peak on demand
         50           3320                      5475                            2225                          1963   reserved base + peak on spot
        146           4088                      5475                            2993                          2228   reserved base + peak on spot
        300           5320                      5475                            4225                          2653   reserved base + peak on spot
        500           6920                      5475                            5825                          3205   reserved base + peak on spot
        730           8760                      5475                            7665                          3840   reserved base + peak on spot
```

**Your turn.** (1) For what peak duration does "all reserved at the peak" become a better deal than "reserved base + peak on demand"? Find the value by hand. (2) Vary the reservation price (0.20 to 0.35): how does the ranking change? (3) What is the limit of the "peak on spot" strategy? (Hint: does the peak fall just when the provider is short of capacity?)

### Application 6.8 — A decision grid, and its sensitivity (section 6.3.6)

**Question.** How can we turn the checklist of section 6.3.6 into a **score** per option, and how much does the result depend on the **weights** we give the criteria?

For a small team with no operations skills, an irregular load and few regulatory constraints, here are scores from 1 (poor) to 5 (excellent) for each option and each criterion, a **teaching invention** open to discussion.

```python
criteria = ["quick start", "load flexibility", "stable cost at high load", "control over data", "skills required", "ease of exit"]
scores = pd.DataFrame(
    [[5, 5, 2, 2, 4, 2],     # public cloud
     [1, 1, 4, 5, 1, 4],     # on premises
     [3, 4, 3, 4, 2, 3],     # hybrid
     [3, 4, 3, 3, 1, 4]],    # multicloud
    index=["public cloud", "on premises", "hybrid", "multicloud"], columns=criteria)

weights0 = np.array([3, 3, 1, 1, 3, 1]) / 12
print("weighted score:", (scores.values @ weights0).round(2), scores.index.tolist())

rng = np.random.default_rng(6208)
W = rng.dirichlet(np.ones(len(criteria)), size=10_000)             # 10,000 random sets of weights
winner = scores.index[(W @ scores.values.T).argmax(axis=1)]
print(pd.Series(winner).value_counts(normalize=True).round(3).to_string())
```
<!--output-->
```text
weighted score: [4.   1.83 3.08 2.83] ['public cloud', 'on premises', 'hybrid', 'multicloud']
public cloud    0.578
on premises     0.183
hybrid          0.137
multicloud      0.101
```

**Your turn.** (1) Which option wins with the starting weights? (2) With random weights, in what proportion of cases does it win? What do you conclude about the robustness of the ranking? (3) Change the scores for a company that already has servers, a stable load and a strict residency constraint: is the ranking reversed?

## Exercises

### Exercise 6.1 ⭐ — The threshold by hand (section 6.1.1)

A server costs \$6,000 and is depreciated over 4 years; running it costs \$1,000 a year. An equivalent machine rents for \$0.40 an hour. There are 8,760 hours in a year. (a) What is the fixed yearly cost of the server? (b) What is its hourly cost if it is used around the clock? (c) From what utilization rate is it cheaper than renting?

### Exercise 6.2 ⭐ — Peak and mean (section 6.1.2)

A demand of 40 units of compute on average reaches a peak of 120. On premises, we buy the capacity of the peak at \$0.030 per unit-hour; in the elastic cloud, we pay for real demand at \$0.050. (a) Compute the yearly cost of both options. (b) From what peak-to-mean ratio does the cloud become cheaper? (c) Is the ratio in this exercise above or below it?

### Exercise 6.3 ⭐⭐ — Minimum latency (section 6.1.4)

Light travels through fiber at about 200,000 km per second. (a) What is the minimum round-trip time between two sites 6,000 km apart? (b) In practice, we observe about 1.5 times this minimum plus 1 ms: what latency should we expect? (c) A page triggers 8 **successive** calls to this faraway region: what is the total delay, and what do you recommend?

### Exercise 6.4 ⭐⭐ — The links of a chain (section 6.1.4)

A service depends on three components in series, with availabilities of 99.9%, 99.95% and 99.5%. (a) What is the availability of the whole, and the number of minutes of downtime per year (one year = 525,600 minutes)? (b) The 99.5% component is doubled with a perfect failover: what is the new availability? (c) Same question if the failover succeeds only 9 times out of 10 (availability of a pair: $a^2+2a(1-a)f$).

### Exercise 6.5 ⭐⭐ — Who is responsible? (section 6.1.5)

For each incident, say who is responsible in an **IaaS** service (a rented virtual machine), then in a **SaaS** service (a turnkey application): (a) a physical disk fails in the data center; (b) a vulnerability in the operating system is patched too late; (c) an employee shares an access with too many rights; (d) a database is exported by mistake to a public storage space; (e) an update of the application breaks a feature.

### Exercise 6.6 ⭐ — Which tier? (section 6.2.2)

You store 5 TB (5,000 GB). Hot tier: \$0.023 per GB per month. Archive tier: \$0.002 per GB per month, plus \$0.030 per GB retrieved. Each month, 4% of the data is read back. (a) Monthly cost in each tier. (b) Share read below which the archive is cheaper than the hot tier.

### Exercise 6.7 ⭐⭐ — Autoscaling by hand (section 6.2.1)

A service receives 600 requests per minute at the peak, two hours a day, and 100 the rest of the time. An instance handles 25 requests per minute and costs \$0.40 an hour. (a) How many instances are needed at the peak and outside it? (b) Cost of a day with fixed capacity at the peak, then with perfect autoscaling. (c) What are the savings, in percent? (d) If instances take 5 minutes to start and the peak builds up in 3 minutes, what happens?

### Exercise 6.8 ⭐⭐ — Which database? (section 6.2.3)

For each need, choose between a managed relational database, a NoSQL database and a data warehouse, and justify your choice in one sentence: (a) the orders of an online shop, with transactions; (b) a dashboard that aggregates billions of rows of sales; (c) the session profile of millions of users, read and written by key; (d) a product catalog whose attributes vary widely from one category to another.

### Exercise 6.9 ⭐⭐ — Combining purchase options (section 6.3.1)

A load consists of 6 machines running permanently, plus 12 extra machines for 100 hours a month. Prices: on demand \$0.40/h; reserved \$0.25/h, billed for 730 h a month; spot \$0.12/h with 15% of the work redone. Compute the monthly cost of four strategies: all on demand, all reserved at the peak, reserved base + peak on demand, reserved base + peak on spot. Which one should you choose, and under what condition on the peak?

### Exercise 6.10 ⭐⭐ — Function or machine? (section 6.3.1)

A function costs \$2.40 per million requests; an equivalent machine costs \$0.12 an hour, for the 730 hours of the month. (a) From how many million requests a month is the machine cheaper? (b) For 10 million requests a month, which option should you choose? (c) Give two non-financial reasons to prefer the other option all the same.

### Exercise 6.11 ⭐⭐ — The egress bill (section 6.3.3)

A service sends out 8 TB a month; egress costs \$0.09 per gigabyte (1 TB = 1,000 GB); compute costs \$120 a month. (a) Monthly egress bill and total bill. (b) With compression by a factor of 4 and a cache that avoids 60% of the remaining egress, what is the new bill? (c) Leaving the provider with 80 TB stored: what is the egress cost, and how long does the transfer take over a 1 Gbit/s link used at 70%?

### Exercise 6.12 ⭐⭐⭐ — The decision brief (section 6.3.6)

A nonprofit of 12 people wants to publish a monthly dashboard about its donations (a few GB of data, including donors' personal data), with a spike in visits during its campaigns. It has no system administrator. Write a one-page decision brief: (a) the recommended choice between public cloud, on premises, hybrid and multicloud; (b) the three criteria from the list (section 6.3.6) that weigh the most; (c) three security and compliance measures to take from the start; (d) an exit plan in three actions; (e) the **limit** of your recommendation.

## Solutions

### Solution 6.1

(a) Depreciation: $6{,}000/4=1{,}500$ dollars a year, plus \$1,000 of running costs: **\$2,500 a year**. (b) Used around the clock: $2{,}500/8{,}760\approx0.285$ dollars an hour. (c) The server is cheaper as soon as $0.285/\tau<0.40$, that is, for $\tau>0.285/0.40\approx$ **71%**.

```python
per_year = 6000 / 4 + 1000
cost_h = per_year / 8760
print(per_year, round(cost_h, 3), round(cost_h / 0.40, 3))
```
<!--output-->
```text
2500.0 0.285 0.713
```

### Solution 6.2

(a) On premises: $120\times0.030\times8{,}760=31{,}536$ dollars; cloud: $40\times0.050\times8{,}760=17{,}520$ dollars. (b) On premises, we pay $\text{peak}\times0.030$; in the cloud, $\text{mean}\times0.050$. The cloud wins if $\text{peak}/\text{mean}>0.050/0.030\approx$ **1.67**. (c) Here the ratio is $120/40=3$: **above**, so the cloud wins, by 44% (17,520 against 31,536).

```python
print(round(120 * 0.030 * 8760), round(40 * 0.050 * 8760), round(0.050 / 0.030, 3), round(1 - 17520 / 31536, 3))
```
<!--output-->
```text
31536 17520 1.667 0.444
```

### Solution 6.3

(a) $2\times6{,}000/200{,}000=0.06$ s, that is **60 ms**, a physical minimum that nothing can reduce. (b) $1.5\times60+1=$ **91 ms**. (c) Eight successive calls: $8\times91=$ **728 ms** before computing anything at all. Recommendation: bring the service closer to the users (a nearer region, a cache), or **group** the calls into one so as to pay the latency only once.

```python
round_trip = 2 * 6000 / 200_000 * 1000
print(round_trip, 1.5 * round_trip + 1, 8 * (1.5 * round_trip + 1))
```
<!--output-->
```text
60.0 91.0 728.0
```

### Solution 6.4

(a) In series, we multiply: $0.999\times0.9995\times0.995\approx0.9935$, or about **3,412 minutes** of downtime a year (more than two days). (b) The perfect pair gives $1-0.005^2=0.999975$; the whole rises to about **99.85%**, or about 801 minutes. (c) The pair with failover at 90% gives $0.995^2+2\times0.995\times0.005\times0.9\approx0.99898$; the whole falls to about **99.75%**, or about 1,323 minutes: redundancy with poor failover loses a good part of its benefit, and the weakest link still dominates.

```python
a = [0.999, 0.9995, 0.995]
series = np.prod(a)
pair = lambda a, f: a * a + 2 * a * (1 - a) * f
for name, avail in [("series", series), ("perfect pair", 0.999 * 0.9995 * pair(0.995, 1.0)), ("pair at 90%", 0.999 * 0.9995 * pair(0.995, 0.9))]:
    print(f"{name:15s} {avail:.5f}  {(1 - avail) * 525_600:7.0f} min")
```
<!--output-->
```text
series          0.99351     3412 min
perfect pair    0.99848      801 min
pair at 90%     0.99748     1323 min
```

### Solution 6.5

| Incident | IaaS | SaaS |
|---|---|---|
| (a) physical disk failure | provider | provider |
| (b) operating system vulnerability patched too late | **you** (you administer the system) | provider |
| (c) access shared with too many rights | **you** | **you** (identities always remain your job) |
| (d) database exported to a public storage space | **you** | **you** (data always remains your job) |
| (e) application update that breaks a feature | **you** (your application) | provider (but you suffer the outage) |

The two rows that **never change** and always fall to you are (c) and (d): identities and data. The service level moves the boundary for the rest.

### Solution 6.6

(a) Hot: $5{,}000\times0.023=$ **\$115**. Archive: $5{,}000\times0.002+5{,}000\times0.04\times0.030=10+6=$ **\$16**. (b) The archive is cheaper as long as $5{,}000\times0.002+5{,}000\,x\times0.030<5{,}000\times0.023$, that is $x<(0.023-0.002)/0.030=$ **0.70**: up to 70% of the data read back each month.

```python
GB = 5000
print(GB * 0.023, GB * 0.002 + GB * 0.04 * 0.030, round((0.023 - 0.002) / 0.030, 2))
```
<!--output-->
```text
115.0 16.0 0.7
```

### Solution 6.7

(a) Peak: $600/25=$ **24 instances**; off-peak: $100/25=$ **4 instances**. (b) Fixed capacity: $24\times24=576$ instance-hours, or **\$230.40**. Perfect autoscaling: $22\times4+2\times24=136$ instance-hours, or **\$54.40**. (c) Savings: $1-136/576\approx$ **76%**. (d) The instances arrive 2 minutes **after** the top of the climb: during this delay, capacity is short and the queue grows, which is what application 6.4 measures. Remedies: start earlier (margin, scheduling ahead of the known time of the peak), keep a minimum number of instances, or choose a unit of compute that starts faster (containers, functions).

```python
ih_fixed, ih_auto = 24 * 24, 22 * 4 + 2 * 24
print(ih_fixed, ih_auto, round(ih_fixed * 0.4, 2), round(ih_auto * 0.4, 2), round(1 - ih_auto / ih_fixed, 3))
```
<!--output-->
```text
576 136 230.4 54.4 0.764
```

### Solution 6.8

(a) **Managed relational**: transactions and integrity (orders). (b) **Data warehouse**: analytical queries over very large volumes, billed by the data read. (c) **Key-value NoSQL**: access by key, high throughput, horizontal scalability. (d) **Document NoSQL**: a flexible schema suited to varying attributes; a relational database with a JSON column is a defensible alternative if the volume stays modest.

### Solution 6.9

Reserved base: $6\times0.25\times730=1{,}095$ dollars; peak: $12\times100=1{,}200$ instance-hours.

| Strategy | Calculation | Monthly cost |
|---|---|---|
| all on demand | $(4{,}380+1{,}200)\times0.40$ | **\$2,232** |
| all reserved at the peak | $18\times0.25\times730$ | **\$3,285** |
| reserved base + peak on demand | $1{,}095+1{,}200\times0.40$ | **\$1,575** |
| reserved base + peak on spot | $1{,}095+1{,}200\times0.12\times1.15$ | **\$1,261** |

The cheapest is **reserved base + peak on spot**, **provided that the work done during the peak can stand interruptions**; otherwise, reserved base + peak on demand. Compared with the latter, "all reserved at the peak" only becomes a better deal if the peak lasts more than $0.25\times730/0.40\approx456$ hours a month, that is, more than 62% of the time.

```python
base, extra, he = 6, 12, 100
base_cost = base * 0.25 * 730
print(round((base * 730 + extra * he) * 0.4), round((base + extra) * 0.25 * 730), round(base_cost + extra * he * 0.4), round(base_cost + extra * he * 0.12 * 1.15))
```
<!--output-->
```text
2232 3285 1575 1261
```

### Solution 6.10

(a) The machine costs $0.12\times730=87.60$ dollars a month; it is cheaper when $2.40\times n>87.60$, that is $n>$ **36.5 million requests a month**. (b) For 10 million: the function costs \$24, against \$87.60: **the function**. (c) Two reasons to prefer the machine all the same: **latency** (no cold start) and **portability** (a container on a machine moves more easily than a function written for a proprietary API). Conversely, in favor of the function: no administration, and no cost when idle.

```python
vm = 0.12 * 730
print(round(vm, 2), round(vm / 2.40, 1), 2.40 * 10)
```
<!--output-->
```text
87.6 36.5 24.0
```

### Solution 6.11

(a) $8{,}000\times0.09=$ **\$720** of egress, or **\$840** in total (egress weighs six times as much as compute). (b) Compression by 4: \$180; a cache avoiding 60% of what remains: $180\times0.4=72$ dollars; plus \$120 of compute: **\$192**, a bill 4.4 times lower. (c) Taking out 80 TB costs $80{,}000\times0.09=$ **\$7,200**. At 1 Gbit/s used at 70%, the throughput is 0.7 Gbit/s: $80\times10^{12}\times8/(0.7\times10^{9})\approx914{,}000$ s, or **about 10.6 days** of continuous transfer.

```python
egress = 8000 * 0.09
print(egress, egress + 120, egress / 4 * 0.4 + 120, 80_000 * 0.09, round(80e12 * 8 / 0.7e9 / 86400, 1))
```
<!--output-->
```text
720.0 840.0 192.0 7200.0 10.6
```

### Solution 6.12

There is no single right answer; here is a defensible one, open to discussion.

(a) **Public cloud**: the nonprofit has neither an administrator nor an investment budget, the load is highly variable (spikes during campaigns), and the volume is a few GB. A **managed service** (analytics application or static site, object storage, managed database) limits the operations work. (b) Criteria that weigh the most: **skills** (none in operations), **load profile** (spikes), **regulatory constraints** (donors' personal data). (c) Measures: **least privilege** with strong authentication for the few accounts; **encryption** and a **region** chosen in a suitable legal area, with a clear data processing agreement; **publishing only aggregated data** on the dashboard, with personal data kept out of the public space; budgets and cost alerts. (d) Exit plan: **open formats** (CSV, Parquet), a monthly **backup** at a second host, and a **description** of the setup in a short document or configuration file. (e) Limit: the prices and retention periods have not been checked; if the volumes or the legal constraints change (health data, for example), the recommendation must be **redone**, with a lawyer.


---

# Chapter 7: ➕ Demo Applications — exercises and applications

> 🧭 This workbook chapter goes with chapter 7 of the book (demo applications with Streamlit and Shiny). Like the chapter, it is **optional**. The **applications** build the book's churn application step by step and add tests, measurements and a log to it; the **exercises** are worked out by hand first, and their **solutions** come at the end. Each exercise names the section of the book that it practices.

> ⚠️ **Everything happens without a browser.** The Streamlit applications are written to a temporary folder and run with the testing tool `AppTest`; the book's Shiny for R is not taken up here. The data (`data/customers_ml.csv`, `data/daily_sales.csv`) are **simulated**.

## Setup

A single cell sets up the environment: libraries, the temporary folder where the applications will be written, paths to the data, and a small function `write` that saves an application file (the pieces of code passed to `write` are joined end to end).

```python
import os, sys, json, tempfile, textwrap, warnings, logging
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
logging.getLogger("streamlit").setLevel(logging.CRITICAL)
from streamlit.testing.v1 import AppTest

TMP = tempfile.mkdtemp(prefix="wb7_", dir=os.environ.get("TMPDIR"))
sys.path.insert(0, TMP)
os.environ["APP_DATA"] = os.path.abspath("data/customers_ml.csv")
os.environ["APP_SALES"] = os.path.abspath("data/daily_sales.csv")

def block(text):
    return textwrap.dedent(text).lstrip("\n")

def write(name, *pieces):
    with open(os.path.join(TMP, name), "w", encoding="utf-8") as f:
        f.write("".join(block(m) for m in pieces))
    return os.path.join(TMP, name)
print("ready")
```
<!--output-->
```text
ready
```

The **model's module** contains the training and the construction of a customer profile (the medians of the dataset, modified by the values typed in). The applications will import it: the model's code stays **outside** the interface.

```python
write("churn_model.py", '''
    import numpy as np
    import pandas as pd
    import lightgbm as lgb

    FEATURES = ["recency_days", "orders_12m", "average_satisfaction", "support_tickets_12m",
                "loyalty_program", "promo_share", "email_open_rate", "tenure_months"]

    def train(path):
        """70% of the customers to learn, 30% to judge the uncertainty."""
        d = pd.read_csv(path)
        X, y = d[FEATURES], d["churn_90d"]
        n = int(0.7 * len(d))
        m = lgb.LGBMClassifier(n_estimators=120, learning_rate=0.05, num_leaves=15, min_child_samples=40,
                               random_state=0, verbose=-1, n_jobs=1).fit(X.iloc[:n], y.iloc[:n])
        return {"model": m, "val_scores": m.predict_proba(X.iloc[n:])[:, 1],
                "y_val": y.iloc[n:].to_numpy(), "median": X.iloc[:n].median()}

    def profile(median, **values):
        x = median.to_dict()
        x.update(values)
        return pd.DataFrame([x])[FEATURES]
''')
```

A small module of counters is used for the measurements; then we train the model once to check that it behaves as in the book.

```python
write("counters.py", "trainings = 0\nsteps = {'load': 0, 'filter': 0, 'aggregate': 0, 'smooth': 0}\n")
import churn_model as cm, counters
from sklearn.metrics import roc_auc_score
M = cm.train(os.environ["APP_DATA"])
print("validation customers:", len(M["y_val"]), "| AUC:", round(roc_auc_score(M["y_val"], M["val_scores"]), 3))
```
<!--output-->
```text
validation customers: 3600 | AUC: 0.849
```

The columns that leak the future (`orders_after_target`) or reveal the programmed truth (`true_segment`) are not among the model's eight features, as in Volume III.

## Applications

### Application 7.1 — Building the churn application step by step (sections 7.1 and 7.2)

**Goal.** Start from an application with a single slider and arrive at the book's application, testing each step without a browser.

**Step 1: a slider and a result.** This is the minimal application: it trains the model, reads the recency, displays the probability.

```python
write("app_v1.py", '''
    import os, sys
    import streamlit as st
    sys.path.insert(0, os.path.dirname(__file__))
    import churn_model as cm

    st.title("Churn risk within 90 days")
    M = cm.train(os.environ["APP_DATA"])
    rec = st.slider("Days since the last order", 0, 365, 60, key="recency")
    x = cm.profile(M["median"], recency_days=rec)
    p = float(M["model"].predict_proba(x)[:, 1][0])
    st.metric("Churn probability", f"{100 * p:.1f}%")
''')
at = AppTest.from_file(os.path.join(TMP, "app_v1.py"), default_timeout=120).run()
print("at the start:", at.metric[0].value)
for r in (10, 200, 365):
    at.slider(key="recency").set_value(r).run()
    print(f"recency {r:3d} days:", at.metric[0].value)
```
<!--output-->
```text
at the start: 3.1%
recency  10 days: 3.4%
recency 200 days: 6.5%
recency 365 days: 11.5%
```

The probability hardly moves between 10 and 60 days (3.4%, then 3.1%), then **increases with recency** (6.5% at 200 days, 11.5% at 365 days), which is the direction we expect.

**Step 2: all the inputs, missing values, the suggestion.** The code is written in three pieces (inputs, computation, display) that we can recombine later. The first one also contains the model's **cache**: without it, every click would train a new model.

```python
PART_A = '''
    import os, sys
    import numpy as np
    import pandas as pd
    import streamlit as st
    sys.path.insert(0, os.path.dirname(__file__))
    import counters
    import churn_model as cm

    @st.cache_resource
    def load(path):
        counters.trainings += 1
        return cm.train(path)

    st.title("Churn risk within 90 days")
    M = load(os.environ["APP_DATA"])
    with st.sidebar:
        rec = st.slider("Days since the last order", 0, 365, 60, key="recency")
        nb = st.number_input("Orders over 12 months", 0, 60, 3, key="orders")
        sat_na = st.checkbox("Satisfaction not available", key="sat_na")
        sat = st.slider("Average satisfaction", 1.0, 5.0, 4.0, 0.1, key="satisfaction", disabled=sat_na)
        tick = st.number_input("Support tickets", 0, 20, 0, key="tickets")
        loy = st.checkbox("Loyalty program", key="loyalty")
'''
```

```python
PART_B = '''
    x = cm.profile(M["median"], recency_days=rec, orders_12m=nb,
                   average_satisfaction=np.nan if sat_na else sat,
                   support_tickets_12m=tick, loyalty_program=int(loy))
    p = float(M["model"].predict_proba(x)[:, 1][0])
    st.metric("Churn probability", f"{100 * p:.1f}%")
    st.info("Suggestion: contact." if p >= 1 / 6 else "Suggestion: no priority contact.")
'''
write("app_v2.py", PART_A, PART_B)
at = AppTest.from_file(os.path.join(TMP, "app_v2.py"), default_timeout=120).run()
print("start          :", at.metric[0].value, "|", at.info[0].value)
at.slider(key="recency").set_value(300).run()
at.slider(key="satisfaction").set_value(2.0).run()
print("300 d, sat. 2.0:", at.metric[0].value, "|", at.info[0].value)
at.checkbox(key="sat_na").check().run()
print("sat. missing   :", at.metric[0].value, "| slider disabled:", at.slider(key="satisfaction").disabled)
```
<!--output-->
```text
start          : 2.8% | Suggestion: no priority contact.
300 d, sat. 2.0: 57.4% | Suggestion: contact.
sat. missing   : 10.1% | slider disabled: True
```

The "Satisfaction not available" box disables the slider and sends a **missing value** to the model, which met such values during training: the probability (10.1%) is not that of a satisfaction of 2.0 (57.4%).

**Step 3: the cache, measured.** We count the trainings for the start and three slider moves, with the cache, then without it.

```python
import streamlit as st

def count_trainings(source):
    st.cache_resource.clear()                       # the cache is shared by functions with the same code: we start from zero
    counters.trainings = 0
    path = write("app_measure.py", source)
    a = AppTest.from_file(path, default_timeout=120).run()
    for v in (300, 150, 60):
        a.slider(key="recency").set_value(v).run()
    return counters.trainings

with_cache = block(PART_A) + block(PART_B)
without = with_cache.replace("@st.cache_resource\n", "")
print("with cache:", count_trainings(with_cache), "training(s) |", "without cache:", count_trainings(without), "training(s)")
```
<!--output-->
```text
with cache: 1 training(s) | without cache: 4 training(s)
```

With the cache, the model is trained **once** for the four runs of the script; without it, **four times**.

**What to do next.** Change `n_estimators` in the module (to 600, for example) and measure the duration: the cost of forgetting the cache grows with the size of the model.

### Application 7.2 — Uncertainty and explanation (sections 7.1.4 and 7.1.5)

**Goal.** Add to the application two elements that make it honest: the rate observed among comparable customers, with its interval, and the contributions of the features to the score.

**Step 1: two more functions in the module.** `neighbors` returns the churn rate observed among the `k` validation customers with the closest scores, with a 95% Wilson interval; `contributions` returns each feature's share of the **log-odds** of the prediction.

```python
write("churn_model.py", open(os.path.join(TMP, "churn_model.py"), encoding="utf-8").read(), '''
    def neighbors(val_scores, y_val, p, k=200):
        idx = np.argsort(np.abs(val_scores - p))[:k]
        n, f, z = len(idx), float(y_val[idx].mean()), 1.96
        center = (f + z * z / (2 * n)) / (1 + z * z / n)
        half = z * np.sqrt(f * (1 - f) / n + z * z / (4 * n * n)) / (1 + z * z / n)
        return n, f, center - half, center + half

    def contributions(model, x):
        """Last value: constant term. Sum = log-odds of the prediction."""
        return model.predict(x, pred_contrib=True)[0]
''')
import importlib; importlib.reload(cm)
x = cm.profile(M["median"], recency_days=300, average_satisfaction=2.0)
p = float(M["model"].predict_proba(x)[:, 1][0])
n, f, low, high = cm.neighbors(M["val_scores"], M["y_val"], p)
print(f"profile 300 d / sat. 2.0: p = {100*p:.1f}%; among {n} neighbors, {100*f:.1f}% churned [{100*low:.1f}, {100*high:.1f}]")
```
<!--output-->
```text
profile 300 d / sat. 2.0: p = 57.4%; among 200 neighbors, 55.0% churned [48.1, 61.7]
```

**Step 2: the identity to check.** The sum of the contributions (constant term included) must give back the log-odds of the score, and therefore the probability through the logistic function. We check it on five profiles drawn at random from the dataset.

```python
d = pd.read_csv(os.environ["APP_DATA"])[cm.FEATURES].sample(5, random_state=0)
c = cm.contributions(M["model"], d)
p_model = M["model"].predict_proba(d)[:, 1]
p_sum = 1 / (1 + np.exp(-M["model"].predict(d, pred_contrib=True).sum(axis=1)))
print("largest gap between the two probabilities:", float(np.abs(p_model - p_sum).max()))
```
<!--output-->
```text
largest gap between the two probabilities: 2.498001805406602e-16
```

**Step 3: the complete application.** The third piece adds the uncertainty, the statement of the cost assumption and the chart of the contributions.

```python
PART_C = '''
    n, rate, low, high = cm.neighbors(M["val_scores"], M["y_val"], p)
    st.caption(f"Among the {n} customers with the closest scores, {100 * rate:.1f}% churned "
               f"(95% interval: {100 * low:.1f} to {100 * high:.1f}%).")
    st.caption("Contact threshold 1/6: a missed churner costs 5 times an unnecessary contact (assumption).")
    c = cm.contributions(M["model"], x)[:-1]
    st.bar_chart(pd.Series(c, index=cm.FEATURES), horizontal=True)
'''
write("app_v3.py", PART_A, PART_B, PART_C)
at = AppTest.from_file(os.path.join(TMP, "app_v3.py"), default_timeout=120).run()
print("exceptions:", len(at.exception), "| captions:", len(at.caption), "| charts:", len(at.get("vega_lite_chart")))
print(at.caption[0].value)
```
<!--output-->
```text
exceptions: 0 | captions: 2 | charts: 1
Among the 200 customers with the closest scores, 5.0% churned (95% interval: 2.7 to 9.0%).
```

The identity of step 2 holds to floating-point precision (the gap is of the order of $10^{-16}$): the explanation displayed **reproduces the score exactly**.

**What to do next.** Compare the interval of the starting profile (2.7 to 9.0%, that is, 6.3 points wide) with that of the profile with 300 days and a satisfaction of 2.0 (48.1 to 61.7%, that is, 13.6 points). The number of neighbors is the same (200); yet the uncertainty is **larger near 50%**, because the variance of a proportion is largest at 50%.

### Application 7.3 — Writing the test suite (section 7.2.5)

**Goal.** Protect the application against regressions, and check that a test really **detects** an error.

**Step 1: a guardrail to test.** Between the inputs and the computation, we insert a consistency check: a satisfaction below 2 with more than 20 orders is a combination that is **absent from the data**.

```python
GUARD = '''
    if not sat_na and sat < 2 and nb > 20:
        st.warning("Combination absent from the training data: unreliable prediction.")
        st.stop()
'''
path_v4 = write("app_v4.py", PART_A, GUARD, PART_B, PART_C)
d = pd.read_csv(os.environ["APP_DATA"])
print("customers with this combination in the dataset:", int(((d.average_satisfaction < 2) & (d.orders_12m > 20)).sum()))
```
<!--output-->
```text
customers with this combination in the dataset: 0
```

**Step 2: the tests.** Each test opens the application, handles the widgets like a user and checks what is displayed. They are written as plain functions; a test **fails** when an assertion is false.

```python
def open_app(path):
    return AppTest.from_file(path, default_timeout=120).run()

def pct(a):
    return float(a.metric[0].value.replace("%", ""))

def test_start(path):
    a = open_app(path)
    assert not a.exception and len(a.metric) == 1

def test_recency_raises_the_risk(path):
    a = open_app(path)
    low = pct(a.slider(key="recency").set_value(10).run())
    high = pct(a.slider(key="recency").set_value(300).run())
    assert high > low, f"{high} <= {low}"
```

Two more tests: one checks an **expected effect** (loyalty lowers the risk), the other the **guardrail**.

```python
def test_loyalty_lowers_the_risk(path):
    a = open_app(path)
    a.slider(key="recency").set_value(300).run()
    a.slider(key="satisfaction").set_value(2.0).run()
    without = pct(a)
    with_loyalty = pct(a.checkbox(key="loyalty").check().run())
    assert with_loyalty < without, f"{with_loyalty} >= {without}"

def test_guardrail(path):
    a = open_app(path)
    a.slider(key="satisfaction").set_value(1.5)
    a.number_input(key="orders").set_value(30)
    a.run()
    assert len(a.warning) == 1 and len(a.metric) == 0
```

```python
TESTS = [test_start, test_recency_raises_the_risk, test_loyalty_lowers_the_risk, test_guardrail]

def run_tests(path):
    for t in TESTS:
        try:
            t(path)
            print("OK    ", t.__name__)
        except AssertionError as e:
            print("FAILED", t.__name__, "-", e)

run_tests(path_v4)
```
<!--output-->
```text
OK     test_start
OK     test_recency_raises_the_risk
OK     test_loyalty_lowers_the_risk
OK     test_guardrail
```

**Step 3: a test that detects nothing is useless.** We break the application on purpose (the loyalty program is no longer passed to the model) and run the suite again: one test must turn red.

```python
broken = block(PART_A) + block(GUARD) + block(PART_B).replace("loyalty_program=int(loy)", "loyalty_program=0") + block(PART_C)
run_tests(write("app_broken.py", broken))
```
<!--output-->
```text
OK     test_start
OK     test_recency_raises_the_risk
FAILED test_loyalty_lowers_the_risk - 57.4 >= 57.4
OK     test_guardrail
```

Only the test that looks at loyalty detects this failure; without it, the broken application would have looked normal (it starts, it displays a number). A test is worth what it **checks**, not the fact that it runs.

### Application 7.4 — Measuring the effect of the cache on a pipeline (section 7.2.4)

**Goal.** Count the steps really run by a sales application with four steps, with and without a cache, then discover a pitfall of the cache.

**Step 1: the application and its counter.** Each step increments a counter; the environment variable `WITH_CACHE` chooses whether or not to decorate the functions.

```python
SALES_A = '''
    import os, sys
    import pandas as pd
    import streamlit as st
    sys.path.insert(0, os.path.dirname(__file__))
    import counters
    cache = st.cache_data if os.environ.get("WITH_CACHE") == "1" else (lambda f: f)

    @cache
    def load(path):
        counters.steps["load"] += 1
        return pd.read_csv(path, parse_dates=["date"])

    @cache
    def filter_year(d, year):
        counters.steps["filter"] += 1
        return d[d["date"].dt.year == year]

    @cache
    def aggregate(d):
        counters.steps["aggregate"] += 1
        return d.set_index("date")["sales"].resample("W").sum()
'''
```

Then the screen: a year selector, a smoothing slider, and the chain of steps.

```python
SALES_B = '''
    year = st.selectbox("Year", [2023, 2024, 2025], index=2, key="year")
    window = st.slider("Smoothing (weeks)", 1, 12, 4, key="window")
    s = aggregate(filter_year(load(os.environ["APP_SALES"]), year))
    counters.steps["smooth"] += 1
    st.line_chart(s.rolling(window, min_periods=1).mean())
'''
write("app_sales.py", SALES_A, SALES_B)
```

**Step 2: the sequence of interactions.** Start, three slider moves, one change of year. The table gives, for each interaction, the steps that ran.

```python
STEPS = ["load", "filter", "aggregate", "smooth"]

def count_steps(with_cache):
    os.environ["WITH_CACHE"] = "1" if with_cache else "0"
    for k in STEPS: counters.steps[k] = 0
    a = AppTest.from_file(os.path.join(TMP, "app_sales.py"), default_timeout=60).run()
    rows, prev = [dict(counters.steps)], dict(counters.steps)
    for target, v in [("window", 2), ("window", 6), ("window", 9), ("year", 2024)]:
        if target == "window":
            a.slider(key="window").set_value(v).run()
        else:
            a.selectbox(key="year").select(v).run()
        rows.append({k: counters.steps[k] - prev[k] for k in STEPS}); prev = dict(counters.steps)
    return pd.DataFrame(rows, index=["start", "smoothing 2", "smoothing 6", "smoothing 9", "year 2024"])

for name, flag in [("without cache", False), ("with cache", True)]:
    t = count_steps(flag)
    print(name, "- total:", int(t.to_numpy().sum()))
    print(t.to_string())
```
<!--output-->
```text
without cache - total: 20
             load  filter  aggregate  smooth
start           1       1          1       1
smoothing 2     1       1          1       1
smoothing 6     1       1          1       1
smoothing 9     1       1          1       1
year 2024       1       1          1       1
with cache - total: 10
             load  filter  aggregate  smooth
start           1       1          1       1
smoothing 2     0       0          0       1
smoothing 6     0       0          0       1
smoothing 9     0       0          0       1
year 2024       0       1          1       1
```

**Step 3: the cache key pitfall.** `st.cache_data` recognizes a computation already done **from its arguments**, not from the content of the file. If the file changes but its path does not, the cache returns the old version. A version that also passes the file's **modification date** avoids the pitfall.

```python
write("app_stale.py", '''
    import os
    import pandas as pd
    import streamlit as st

    @st.cache_data
    def read(path):
        return pd.read_csv(path)

    @st.cache_data
    def read_versioned(path, version):
        return pd.read_csv(path)

    path = os.environ["TEST_CSV"]
    st.write(f"without version: {len(read(path))} rows")
    st.write(f"with version: {len(read_versioned(path, os.path.getmtime(path)))} rows")
''')
os.environ["TEST_CSV"] = os.path.join(TMP, "small.csv")
pd.DataFrame({"x": [1, 2, 3]}).to_csv(os.environ["TEST_CSV"], index=False)
a = AppTest.from_file(os.path.join(TMP, "app_stale.py"), default_timeout=60).run()
print("before the update:", [m.value for m in a.markdown])
pd.DataFrame({"x": range(10)}).to_csv(os.environ["TEST_CSV"], index=False)
os.utime(os.environ["TEST_CSV"], (2_000_000_000, 2_000_000_000))     # a different modification date, without waiting
print("after the update :", [m.value for m in a.run().markdown])
```
<!--output-->
```text
before the update: ['without version: 3 rows', 'with version: 3 rows']
after the update : ['without version: 3 rows', 'with version: 10 rows']
```

### Application 7.5 — Extending the mini reactive system (section 7.3.2)

**Goal.** Take the book's miniature again, check that it never computes the same node twice in a **diamond** graph, and that a node nobody asks for is **never** computed.

**Step 1: the miniature.** This is the book's code, in two blocks.

```python
class Node:
    """An input (f=None) or a computation that depends on other nodes."""
    active = None
    def __init__(self, f=None, value=None):
        self.f, self.value, self.valid = f, value, f is None
        self.readers = set()
    def __call__(self):
        if Node.active is not None:
            self.readers.add(Node.active)
        if not self.valid:
            before, Node.active = Node.active, self
            self.value, self.valid = self.f(), True
            Node.active = before
        return self.value
    def invalidate(self):
        self.valid = self.f is None
        readers, self.readers = self.readers, set()
        for n in readers:
            if n.valid:
                n.invalidate()
```

```python
OUTPUTS = []
def output(f):
    n = Node(f); OUTPUTS.append(n); return n
def set_input(n, value):
    if value != n.value:
        n.value = value
        n.invalidate()
def refresh():
    for s in OUTPUTS:
        if not s.valid:
            s()
```

**Step 2: a diamond.** The input `a` feeds two computations `b` and `c`, which both feed `d`, which is displayed. A fifth node, `unused`, depends on `a` but is read by nobody.

```python
calls = {k: 0 for k in "bcdu"}
a = Node(value=1)
def calc_b(): calls["b"] += 1; return a() + 1
def calc_c(): calls["c"] += 1; return a() * 2
b, c = Node(calc_b), Node(calc_c)
def calc_d(): calls["d"] += 1; return b() + c()
def calc_u(): calls["u"] += 1; return a() * 100
d, unused = output(calc_d), Node(calc_u)

refresh()
print("start        : d =", d.value, "| calls:", calls)
set_input(a, 5); refresh()
print("a becomes 5  : d =", d.value, "| calls:", calls)
set_input(a, 5); refresh()
print("a stays at 5 : d =", d.value, "| calls:", calls)
```
<!--output-->
```text
start        : d = 4 | calls: {'b': 1, 'c': 1, 'd': 1, 'u': 0}
a becomes 5  : d = 16 | calls: {'b': 2, 'c': 2, 'd': 2, 'u': 0}
a stays at 5 : d = 16 | calls: {'b': 2, 'c': 2, 'd': 2, 'u': 0}
```

Each computation of the diamond runs **once** per change, and `d` is not computed twice although it has two parents; `unused`, which nobody reads, is **never** computed (counter `u` at zero); finally, setting `a` to the same value again **triggers nothing**.

**What to do next.** Add a second output `e` that reads `b`: does a change of `a` recompute `b` once or twice? (Expected answer: once, because `b` is memoized.)

### Application 7.6 — Preparing to go live (sections 7.4.1 to 7.4.4 and 7.4.7)

**Goal.** Put the four basic practices to work: a configuration read from outside and **validated**, a log without values in the clear, pinned versions, a license inventory.

**Step 1: a configuration that fails clearly.** The function reads environment variables, applies default values and cleanly refuses an invalid value; we test it in four situations.

```python
def read_config(env):
    cfg = {"data": env.get("APP_DATA"), "threshold": env.get("APP_THRESHOLD", "0.1667")}
    if not cfg["data"]:
        raise ValueError("APP_DATA is missing: give the data file.")
    try:
        cfg["threshold"] = float(cfg["threshold"])
    except ValueError:
        raise ValueError(f"APP_THRESHOLD is invalid: {cfg['threshold']!r} is not a number.") from None
    if not 0 < cfg["threshold"] < 1:
        raise ValueError("APP_THRESHOLD must be strictly between 0 and 1.")
    return cfg

for name, env in [("valid", {"APP_DATA": "d.csv"}), ("missing file", {}), ("unreadable threshold", {"APP_DATA": "d.csv", "APP_THRESHOLD": "abc"}), ("threshold off limits", {"APP_DATA": "d.csv", "APP_THRESHOLD": "1.5"})]:
    try:
        print(f"{name:20s}: {read_config(env)}")
    except ValueError as e:
        print(f"{name:20s}: error - {e}")
```
<!--output-->
```text
valid               : {'data': 'd.csv', 'threshold': 0.1667}
missing file        : error - APP_DATA is missing: give the data file.
unreadable threshold: error - APP_THRESHOLD is invalid: 'abc' is not a number.
threshold off limits: error - APP_THRESHOLD must be strictly between 0 and 1.
```

**Step 2: a log without values in the clear, then its use.** The session identifier is hashed, the values are reduced to ranges; we then read the log to count the events.

```python
import hashlib, time
from collections import Counter

def log_event(path, event, session, **fields):
    row = {"ts": time.time(), "event": event,
           "session": hashlib.sha256(session.encode()).hexdigest()[:8], **fields}
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")

def to_range(v, bounds):
    return next((f"<{b}" for b in bounds if v < b), f">={bounds[-1]}")

path = os.path.join(TMP, "log.jsonl")
rng = np.random.default_rng(0)
for i in range(40):
    r, p = int(rng.integers(0, 366)), float(rng.beta(1, 6))
    log_event(path, "simulation", f"session-{i % 7}", recency=to_range(r, [90, 180]), risk=to_range(p, [0.1, 0.3]))
log_event(path, "error", "session-3", type="input out of bounds")
rows = [json.loads(l) for l in open(path, encoding="utf-8")]
print("events:", dict(Counter(l["event"] for l in rows)))
print("distinct sessions:", len({l["session"] for l in rows}))
print("risks by range:", dict(sorted(Counter(l.get("risk") for l in rows if l["event"] == "simulation").items())))
```
<!--output-->
```text
events: {'simulation': 40, 'error': 1}
distinct sessions: 7
risks by range: {'<0.1': 19, '<0.3': 15, '>=0.3': 6}
```

**Step 3: pinned versions and licenses.** A single table for both: the installed version (to be copied into `requirements.txt`) and the declared license, with a flag for so-called **copyleft** licenses (the GPL family), which deserve a careful reading before you distribute software.

```python
from importlib import metadata as md

def license_of(name):
    m = md.metadata(name)
    classes = [c.split("::")[-1].strip() for c in (m.get_all("Classifier") or []) if c.startswith("License ::")]
    field = (m.get("License") or "").strip().splitlines()
    return m.get("License-Expression") or " ; ".join(classes) or (field[0][:40] if field else "not declared")

names = ["streamlit", "lightgbm", "pandas", "numpy", "scikit-learn", "matplotlib"]
inv = pd.DataFrame({"version": [md.version(n) for n in names], "license": [license_of(n) for n in names]}, index=names)
inv["copyleft?"] = inv["license"].str.contains("GPL", case=False)
print(inv.to_string())
```
<!--output-->
```text
             version                                             license  copyleft?
streamlit     1.65.0                                          Apache-2.0      False
lightgbm       4.7.0                                                 MIT      False
pandas         3.0.6                                         BSD License      False
numpy          2.5.3  BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0      False
scikit-learn   1.9.1                                        BSD-3-Clause      False
matplotlib    3.11.2                  Python Software Foundation License      False
```

A "not declared" license does **not** mean "free of rights": it means that you must look for the information elsewhere (the project's repository, a `LICENSE` file).

### Application 7.7 — Application or API? (section 7.4.9)

**Goal.** Separate the model from the interface: a small prediction service (a function that receives a request and returns a response, with validation), then an application that no longer knows the model.

**Step 1: the service.** It loads the model **once**, validates the request, returns the probability and the **version** of the model. Errors are returned as a list, as an API would do.

```python
write("scoring_service.py", '''
    import os
    import numpy as np
    import churn_model as cm

    VERSION = "churn-2026.10"
    BOUNDS = {"recency_days": (0, 365), "orders_12m": (0, 60), "average_satisfaction": (1.0, 5.0),
              "support_tickets_12m": (0, 20), "loyalty_program": (0, 1)}
    _M = cm.train(os.environ["APP_DATA"])          # loaded only once, at import time

    def score(request):
        errors = [f"{k} outside {b}" for k, b in BOUNDS.items()
                  if k in request and request[k] is not None and not b[0] <= request[k] <= b[1]]
        errors += [f"unknown field: {k}" for k in request if k not in BOUNDS]
        if errors:
            return {"version": VERSION, "errors": errors}
        x = cm.profile(_M["median"], **{k: (np.nan if v is None else v) for k, v in request.items()})
        return {"version": VERSION, "probability": float(_M["model"].predict_proba(x)[:, 1][0]), "errors": []}
''')
import scoring_service as svc
for request in [{"recency_days": 300, "average_satisfaction": 2.0}, {"recency_days": 900}, {"color": "blue"}]:
    print(request, "->", svc.score(request))
```
<!--output-->
```text
{'recency_days': 300, 'average_satisfaction': 2.0} -> {'version': 'churn-2026.10', 'probability': 0.5735396712863174, 'errors': []}
{'recency_days': 900} -> {'version': 'churn-2026.10', 'errors': ['recency_days outside (0, 365)']}
{'color': 'blue'} -> {'version': 'churn-2026.10', 'errors': ['unknown field: color']}
```

**Step 2: an application that no longer embeds the model.** It sends the values typed in to the service and displays the response. We check that it displays **the same number** as the standalone application of application 7.1.

```python
write("app_client.py", '''
    import streamlit as st
    import scoring_service as svc

    st.title("Churn risk within 90 days (client of the service)")
    rec = st.slider("Days since the last order", 0, 365, 60, key="recency")
    sat = st.slider("Average satisfaction", 1.0, 5.0, 4.0, 0.1, key="satisfaction")
    r = svc.score({"recency_days": rec, "average_satisfaction": sat})
    if r["errors"]:
        st.error("; ".join(r["errors"]))
        st.stop()
    st.metric("Churn probability", f"{100 * r['probability']:.1f}%")
    st.caption(f"Model {r['version']}")
''')
client = AppTest.from_file(os.path.join(TMP, "app_client.py"), default_timeout=120).run()
client.slider(key="recency").set_value(300).run()
client.slider(key="satisfaction").set_value(2.0).run()
standalone = AppTest.from_file(os.path.join(TMP, "app_v2.py"), default_timeout=120).run()
standalone.slider(key="recency").set_value(300).run()
standalone.slider(key="satisfaction").set_value(2.0).run()
print("client application    :", client.metric[0].value, client.caption[0].value)
print("standalone application:", standalone.metric[0].value)
```
<!--output-->
```text
client application    : 57.4% Model churn-2026.10
standalone application: 57.4%
```

Both display the same probability (the default values of the standalone application's other inputs equal the medians that the service uses for the features not entered). The interface has lost all knowledge of the model: we can change the model by changing only the **version** of the service.

**Step 3: the decision grid.** Four signs (section 7.4.9) turn the question "application or API?" into a simple rule that we apply to situations.

```python
signs = ["another program calls the model", "several teams or interfaces", "independent model updates", "availability required"]
situations = {
    "demo for the owner": [0, 0, 0, 0],
    "the website must display a score": [1, 0, 0, 0],
    "CRM software + website + application": [1, 1, 0, 0],
    "customer service tool, open all day": [0, 0, 1, 1],
}
def recommendation(v):
    n = sum(v)
    return "stay with the application" if n == 0 else "API to be considered" if n == 1 else "API recommended"
grid = pd.DataFrame(situations, index=signs).T
grid["recommendation"] = [recommendation(v) for v in situations.values()]
print(grid.to_string())
```
<!--output-->
```text
                                      another program calls the model  several teams or interfaces  independent model updates  availability required             recommendation
demo for the owner                                                  0                            0                          0                      0  stay with the application
the website must display a score                                    1                            0                          0                      0       API to be considered
CRM software + website + application                                1                            1                          0                      0            API recommended
customer service tool, open all day                                 0                            0                          1                      1            API recommended
```

The grid is deliberately simple: it does not replace judgment, but it forces you to **name** the signs before deciding.

## Exercises

### Exercise 7.1 ⭐ — Demo, prototype or product? (section 7.1.1)

Classify each situation as a **demo**, a **prototype** or a **product**, and say which requirement is still missing, according to the table of section 7.1.1: (a) a tool that twelve account managers open every morning; (b) a notebook in which the author moves the sliders in front of the owner; (c) a page that three pilot users try without the author.

### Exercise 7.2 ⭐⭐ — An absent combination (section 7.1.3)

With `customers_ml.csv`, count the customers who have both more than 10 orders over twelve months and more than 240 days since their last order. What can we conclude for a guardrail of the application? Propose a rule based on the **data** (a percentile), not on intuition.

### Exercise 7.3 ⭐⭐ — Reading the interval (section 7.1.4)

Program the 95% Wilson interval for an observed proportion of 20% and samples of 50, 200, 800 and 3,200 customers. Compute the width of each interval. How does it change when the number of customers is **multiplied by four**?

### Exercise 7.4 ⭐ — How many runs? (sections 7.2.1 and 7.2.2)

A Streamlit application contains a slider and a button, and a counter increments at each run of the script. The user opens the page, moves the slider three times and clicks the button twice. How many times did the script run? Check with `AppTest`.

### Exercise 7.5 ⭐⭐ — `cache_data` or `cache_resource`? (section 7.2.4)

For each of the following objects, choose `cache_data`, `cache_resource` or **no cache**, and justify your choice: (a) a sales DataFrame read from a file; (b) the trained model; (c) a connection to a database; (d) the list of values typed in by the current user; (e) the result of an aggregation that depends on the chosen year. Then demonstrate with a small application that modifying in place a DataFrame returned by `cache_data` does not modify the cache.

### Exercise 7.6 ⭐⭐ — Writing a test (section 7.2.5)

Write two tests for the application of application 7.2: (1) ticking "Satisfaction not available" disables the satisfaction slider; (2) for a recency of 300 days and a satisfaction of 2.0, the suggestion is "contact", whereas for 10 days and a satisfaction of 4.5 it is not.

### Exercise 7.7 ⭐⭐⭐ — The counter that stays at 1 (section 7.2.6)

The script below should count the clicks on a button, but however many times you click, it displays 1. Explain why, correct it with `st.session_state`, and show with `AppTest` that three clicks do give 3.

```python
import streamlit as st
n = 0
if st.button("Add", key="add"):
    n += 1
st.write("clicks:", n)
```

### Exercise 7.8 ⭐ — Streamlit, Shiny or something else? (section 7.3.5)

For each situation, name the most suitable tool and say why: (a) showing the owner, this afternoon, the churn model written in Python; (b) a dashboard with fifteen interdependent filters, maintained by a team that works in R; (c) a system that must be called by the company's website.

### Exercise 7.9 ⭐⭐ — What is recomputed? (sections 7.3.1 and 7.3.2)

A graph contains the inputs `a` and `b`, the computations `c = f(a)` and `d = g(b, c)`, and two outputs: `s1` reads `d` and `s2` reads `c`. When only `b` changes, which nodes are recomputed? And when `a` changes? Predict, then check with the miniature of application 7.5.

### Exercise 7.10 ⭐⭐⭐ — Reading without depending (section 7.3.4)

Add to the miniature a function `isolate(node)` that returns the value of a node **without** creating a dependency (the equivalent of Shiny's `isolate()`). Show that an output that reads `x` directly is recomputed when `x` changes, and that an output that reads `x` through `isolate(x)` is not.

### Exercise 7.11 ⭐ — What should go in the log? (section 7.4.4)

For each of these fields, say whether it should be **kept as it is**, **hashed**, **reduced to a range** or **not logged**: (a) the timestamp; (b) the session identifier; (c) the recency typed in; (d) the identifier of the customer queried; (e) the version of the model; (f) the message of an exception; (g) the platform's API key.

### Exercise 7.12 ⭐⭐ — Choosing the text color (section 7.4.6)

For each color of the palette `{blue: #2a78d6, orange: #eb6834, aqua: #1baf7a, violet: #4a3aa7, red: #e34948}`, compute the contrast ratio of **white** text (#ffffff) and **black** text (#0b0b0b) on this background, then choose the better text color automatically. How many backgrounds reach the 4.5:1 threshold with their better text?

### Exercise 7.13 ⭐⭐ — Spotting the licenses to examine (section 7.4.7)

Write a function that, for a list of installed packages, returns those whose declared license is **not** in a list of permissive licenses (MIT, BSD, Apache, PSF, Zlib…). Apply it to ten packages of the environment. What are the **limits** of this automatic detection?

### Exercise 7.14 ⭐⭐⭐ — Application or API: the decision paper (section 7.4.9)

A team of forty advisers has been using the churn application for three months. The online sales department now asks for the **website** to display a score as well. Write, in one page, the decision paper: situation, signs present (grid of application 7.7), proposed architecture, what stays in the application, what moves to the service, and three risks to watch.

## Solutions

### Solution 7.1

- (a) **Product**: twelve users, every day. It needs **reliability**, **security** (access, secrets), **monitoring** and **maintenance**: a demo has none of these.
- (b) **Demo**: the author is there and knows what not to touch. The requirement is that the screen be **clear** and **honest** (assumptions, simulated data).
- (c) **Prototype**: the challenge is to be **usable without the author**, hence clear error messages, default values, bounds.

### Solution 7.2

```python
d = pd.read_csv("data/customers_ml.csv")
combo = (d.orders_12m > 10) & (d.recency_days > 240)
print("customers with > 10 orders AND > 240 days since the last one:", int(combo.sum()))
print("customers with > 10 orders:", int((d.orders_12m > 10).sum()), "| with > 240 days:", int((d.recency_days > 240).sum()))
print("99th percentile of the orders:", d.orders_12m.quantile(0.99))
```
<!--output-->
```text
customers with > 10 orders AND > 240 days since the last one: 2
customers with > 10 orders: 766 | with > 240 days: 2182
99th percentile of the orders: 17.0
```

Only **2** customers out of 12,000 combine the two, whereas 766 have more than 10 orders and 2,182 have gone more than 240 days without ordering: a very active customer has, almost always, ordered recently. A rule based on the data: **warn** when a value exceeds the observed 99th percentile, and when a **combination** has no representative in the dataset. The model has learned nothing about these zones; it **extrapolates** there.

### Solution 7.3

```python
def wilson(f, n, z=1.96):
    center = (f + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(f * (1 - f) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return center - half, center + half

width = {}
for n in (50, 200, 800, 3200):
    low, high = wilson(0.20, n)
    width[n] = high - low
    print(f"n = {n:4d}: [{100 * low:.1f}, {100 * high:.1f}]%, width {100 * width[n]:.1f} points")
print("ratio of the widths when n is multiplied by 4:", [round(float(width[a] / width[b]), 2) for a, b in [(50, 200), (200, 800), (800, 3200)]])
```
<!--output-->
```text
n =   50: [11.2, 33.0]%, width 21.8 points
n =  200: [15.0, 26.1]%, width 11.0 points
n =  800: [17.4, 22.9]%, width 5.5 points
n = 3200: [18.7, 21.4]%, width 2.8 points
ratio of the widths when n is multiplied by 4: [1.97, 1.99, 2.0]
```

The width is **divided by about 2** (from 1.97 to 2.00) when the sample is multiplied by 4, which is the $1/\sqrt{n}$ law: an estimate twice as precise costs four times as much data.

### Solution 7.4

```python
write("app_ex74.py", '''
    import os, sys
    import streamlit as st
    sys.path.insert(0, os.path.dirname(__file__))
    import counters
    counters.runs = getattr(counters, "runs", 0) + 1
    v = st.slider("Value", 0, 10, 5, key="v")
    if st.button("Submit", key="b"):
        st.write("submitted", v)
''')
counters.runs = 0
a = AppTest.from_file(os.path.join(TMP, "app_ex74.py"), default_timeout=60).run()
for v in (2, 7, 9):
    a.slider(key="v").set_value(v).run()
for _ in range(2):
    a.button(key="b").click().run()
print("runs:", counters.runs)
```
<!--output-->
```text
runs: 6
```

One run at the start, plus one per interaction (three slider moves, two clicks): the script reruns at **every** interaction, whether the user changed a value or clicked.

### Solution 7.5

| Object | Choice | Justification |
|---|---|---|
| (a) sales DataFrame | `cache_data` | **data**: each caller receives their own copy, with no risk of one caller's changes reaching another |
| (b) trained model | `cache_resource` | a heavy, read-only **resource**, shared by everyone |
| (c) connection to a database | `cache_resource` | an object that cannot be copied; a single one for all users |
| (d) values typed in by the user | **no cache**: `st.session_state` | specific to one person; a shared cache would leak them |
| (e) aggregation for the chosen year | `cache_data` | a result that depends on arguments (the year); one result per year |

```python
write("app_ex75.py", '''
    import streamlit as st
    import pandas as pd

    @st.cache_data
    def table():
        return pd.DataFrame({"x": [1, 2, 3]})

    t = table()
    t.loc[0, "x"] = 99                  # in-place modification of the object received
    st.write("value read again from the cache:", int(table().loc[0, "x"]))
''')
a = AppTest.from_file(os.path.join(TMP, "app_ex75.py"), default_timeout=60).run()
print(a.markdown[0].value)
```
<!--output-->
```text
value read again from the cache: `1`
```

The value read again is still the original one: with `cache_data`, the caller works on a **copy**. With `cache_resource`, the modification would be visible to everyone.

### Solution 7.6

```python
def test_missing_satisfaction_box(path):
    a = AppTest.from_file(path, default_timeout=120).run()
    assert not a.slider(key="satisfaction").disabled
    a.checkbox(key="sat_na").check().run()
    assert a.slider(key="satisfaction").disabled

def test_suggestion(path):
    a = AppTest.from_file(path, default_timeout=120).run()
    a.slider(key="recency").set_value(300).run()
    a.slider(key="satisfaction").set_value(2.0).run()
    assert a.info[0].value == "Suggestion: contact."
    a.slider(key="recency").set_value(10).run()
    a.slider(key="satisfaction").set_value(4.5).run()
    assert "no priority contact" in a.info[0].value

for t in (test_missing_satisfaction_box, test_suggestion):
    t(path_v4)
    print("OK", t.__name__)
```
<!--output-->
```text
OK test_missing_satisfaction_box
OK test_suggestion
```

### Solution 7.7

The script **reruns** at every click: the ordinary variable `n` is created again at 0 on every run, then incremented by 1 when the button has just been clicked. So it can only be 0 or 1. The counter must be stored in `st.session_state`, which survives reruns.

```python
bug = '''
    import streamlit as st
    n = 0
    if st.button("Add", key="add"):
        n += 1
    st.write("clicks:", n)
'''
fixed = '''
    import streamlit as st
    if "n" not in st.session_state:
        st.session_state.n = 0
    if st.button("Add", key="add"):
        st.session_state.n += 1
    st.write("clicks:", st.session_state.n)
'''
for name, src in [("faulty version", bug), ("corrected version", fixed)]:
    a = AppTest.from_file(write("app_ex77.py", src), default_timeout=60).run()
    for _ in range(3):
        a.button(key="add").click().run()
    print(name, "->", a.markdown[-1].value)
```
<!--output-->
```text
faulty version -> clicks: `1`
corrected version -> clicks: `3`
```

### Solution 7.8

- (a) **Streamlit**: the model is in Python, this is a demo, one page is enough; it is the quickest tool to get started with.
- (b) **Shiny for R**: an R team, and interdependent filters, which the reactive graph handles naturally (each filter invalidates only what depends on it).
- (c) **Neither**: this need calls for a scoring **API** (chapter 4, section 4.2), called by a program and not by a person.

### Solution 7.9

When only `b` changes, only `d` depends on `b`: `d` and `s1` are recomputed; `c` and `s2` are **not**. When `a` changes, `c` is out of date, and therefore so are `d` (which reads `c`), `s1` and `s2`: everything is recomputed except `b` (an input).

```python
cnt = {k: 0 for k in "cd"} | {"s1": 0, "s2": 0}
ea, eb = Node(value=1), Node(value=1)
def f_c(): cnt["c"] += 1; return ea() + 1
nc = Node(f_c)
def f_d(): cnt["d"] += 1; return eb() + nc()
nd = Node(f_d)
OUTPUTS.clear()
def f_s1(): cnt["s1"] += 1; return nd()
def f_s2(): cnt["s2"] += 1; return nc()
output(f_s1); output(f_s2); refresh()
def after(name, target, v):
    before = dict(cnt); set_input(target, v); refresh()
    print(name, {k: cnt[k] - before[k] for k in cnt})
after("b changes:", eb, 5)
after("a changes:", ea, 5)
```
<!--output-->
```text
b changes: {'c': 0, 'd': 1, 's1': 1, 's2': 0}
a changes: {'c': 1, 'd': 1, 's1': 1, 's2': 1}
```

### Solution 7.10

It is enough to read the node while **suspending** the "active" node: with no current reader, no dependency is recorded.

```python
def isolate(n):
    before, Node.active = Node.active, None
    try:
        return n()
    finally:
        Node.active = before

OUTPUTS.clear()
x = Node(value=1)
runs = {"direct": 0, "isolated": 0}
def read_direct(): runs["direct"] += 1; return x()
def read_isolated(): runs["isolated"] += 1; return isolate(x)
output(read_direct); output(read_isolated); refresh()
set_input(x, 2); refresh()
set_input(x, 3); refresh()
print("runs after two changes of x:", runs, "(the start counts for 1)")
```
<!--output-->
```text
runs after two changes of x: {'direct': 3, 'isolated': 1} (the start counts for 1)
```

The output that reads `x` directly is recomputed at every change; the one that goes through `isolate` is computed only at the start, which is exactly what we want for a value "read at the moment of the click" (and not "followed all the time").

### Solution 7.11

| Field | Treatment | Why |
|---|---|---|
| (a) timestamp | **keep** | essential, no personal data |
| (b) session identifier | **hash** | lets us count the sessions without identifying anyone |
| (c) recency typed in | **range** | the exact value adds nothing to the monitoring |
| (d) identifier of the customer queried | **do not log** (or hash, with a written reason) | personal data; the log would become a sensitive file |
| (e) version of the model | **keep** | essential for interpreting an anomaly |
| (f) exception message | **keep, after checking** | useful for diagnosis, but it may contain paths or values |
| (g) API key | **never log** | a secret written in a log is a lost secret |

### Solution 7.12

```python
def luminance(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def contrast(a, b):
    high, low = sorted([luminance(a), luminance(b)], reverse=True)
    return (high + 0.05) / (low + 0.05)

backgrounds = {"blue": "#2a78d6", "orange": "#eb6834", "aqua": "#1baf7a", "violet": "#4a3aa7", "red": "#e34948"}
rows = []
for name, f in backgrounds.items():
    b, n = contrast("#ffffff", f), contrast("#0b0b0b", f)
    rows.append((name, round(b, 2), round(n, 2), "white" if b >= n else "black", max(b, n) >= 4.5))
t = pd.DataFrame(rows, columns=["background", "white", "black", "better text", "≥ 4.5"]).set_index("background")
print(t.to_string())
print("backgrounds that reach 4.5 with their better text:", int(t["≥ 4.5"].sum()), "out of", len(t))
```
<!--output-->
```text
            white  black better text  ≥ 4.5
background                                 
blue         4.42   4.46       black  False
orange       3.20   6.15       black   True
aqua         2.82   6.99       black   True
violet       8.56   2.30       white   True
red          3.95   4.98       black   True
backgrounds that reach 4.5 with their better text: 4 out of 5
```

**Blue** narrowly fails with both texts (4.42 in white, 4.46 in black): in that case the **background must be darkened or lightened**. For orange, aqua and red, **black** text is the right choice, contrary to the intuition that calls for white on a bright color.

### Solution 7.13

```python
PERMISSIVE = ("MIT", "BSD", "APACHE", "PSF", "PYTHON SOFTWARE FOUNDATION", "ZLIB", "ISC", "0BSD", "CC0")

def to_examine(packages):
    """Packages whose declared license contains no word from the permissive list."""
    return {name: license_of(name) for name in packages if not any(p in license_of(name).upper() for p in PERMISSIVE)}

ten = ["streamlit", "lightgbm", "pandas", "numpy", "scikit-learn", "matplotlib", "certifi", "tqdm", "psutil", "protobuf"]
print({name: license_of(name) for name in ["certifi", "tqdm"]})
print("to examine:", to_examine(ten))
```
<!--output-->
```text
{'certifi': 'Mozilla Public License 2.0 (MPL 2.0)', 'tqdm': 'MPL-2.0 AND MIT'}
to examine: {'certifi': 'Mozilla Public License 2.0 (MPL 2.0)'}
```

`certifi` (MPL-2.0) is indeed flagged. But `tqdm`, whose license is `MPL-2.0 AND MIT`, **is not**: the word "MIT" is enough to let it through. This is the first limit: the detection relies on **free text** that each project fills in its own way, and a **compound** license containing a permissive word wrongly passes. The other limits: a "not declared" license is flagged but not resolved; a package's license says nothing about that of **its dependencies**, nor about that of the **data** and the **model**. The tool sorts, it does not judge.

### Solution 7.14

An acceptable paper contains the following elements.

- **Situation.** Forty advisers have been using the application for three months; the online sales department wants a score on the website.
- **Signs present.** *Another program calls the model* (the website) and *several interfaces*: two signs out of four, hence "API recommended" with the grid of application 7.7. Availability will become a requirement as soon as the website depends on the service.
- **Architecture.** A **prediction service** (an API) loads a **versioned** model; the advisers' application and the website are two **clients** of it.
- **Stays in the application.** The interface, the explanations displayed, the suggestion and the warning about combinations never seen before.
- **Moves to the service.** The loading of the model, the **validation of requests**, the version, the **log** and the monitoring.
- **Three risks.** (1) A website that calls the service with out-of-range or missing values: the validation must answer with a clear error. (2) A **drift** of the data (chapter 4, section 4.7) that degrades the model without anyone seeing it. (3) **Downtime** of the service which, with no fallback planned, leaves the website unable to display a score: plan a default behavior.


---

# Volume project and self-assessment — exercises and applications

> 🧭 This workbook chapter closes Volume IV. It contains the **volume project**: take the churn model of Volume III and turn it into a **system** (a reproducible, tested pipeline, experiment tracking, a service that validates its inputs, monitoring that detects drift), then the **self-assessment**. It asks for no new concept: each step points to the section of the book that explains it. Everything runs **offline**, in temporary folders.

## Volume project

### P.1 The brief

In Volume III, the owner obtained a model that predicts which customers will place no order within the next 90 days. She now wants the customer relations team to receive these scores **every morning**. She sets five requirements:

1. **Reproducible**: it must be possible to retrain the model and get the same results.
2. **Versioned and traceable**: at any moment, we must know which model is serving, trained with which data and which settings.
3. **Served through an API** that **refuses** invalid data instead of producing an absurd score.
4. **Monitored**: she must be warned if today's customers no longer look like those of the training.
5. **Replaceable without risk**: a new model must go into service only if it is better, and we must be able to roll back.

The method follows eight steps, each one supported by a chapter of the book:

| Step | Question | Chapter of the book |
|---|---|---|
| P.2 Structure | Where do the code, the configuration and the seeds live? | 4.1 |
| P.3 Tested pipeline | Are the data sound? Is the model reproducible? | 4.1 |
| P.4 Track | Which model, which settings, which metrics? | 4.5 |
| P.5 Serve | How do we expose the model without accepting just anything? | 4.2, 4.6 |
| P.6 Log and monitor | Are the customers changing? | 4.3, 4.7 |
| P.7 Decide on retraining | Does the drift damage the performance? | 4.7, 4.3 |
| P.8 Automate | How do we replay all this without intervention? | 4.4, 4.6 |
| P.9 Report | Can we go into production? | 4.1 to 4.3 |

> 📦 **The data.** We use the file `data/customers_ml.csv` of Volume III again (12,000 customers, target `churn_90d`), which is **simulated**. An important reminder: the column `orders_after_target` is the **data leakage** of Volume III (it describes the future) and `true_segment` is a hidden truth: neither may enter the model. Part of the work in this study is to **prevent them mechanically** from getting in.

### P.2 Step 1: structure and configure

We start by separating what **changes** (the configuration) from what **does not change** (the code). All the rest of the project reads this configuration.

```python
import json, os, tempfile, warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
WORK = tempfile.mkdtemp(prefix="mlops_project_")          # everything the project writes lives here, then disappears

CONFIG = {
    "seed": 7,
    "excluded_columns": ["customer_id", "churn_90d", "spend_6m", "true_segment", "orders_after_target"],
    "target": "churn_90d",
    "test_share": 0.25,
    "psi_alert_threshold": 0.2,
    "decision_threshold": 0.20,
}
data = pd.read_csv("data/customers_ml.csv")
print(data.shape, "| churn rate:", round(data[CONFIG["target"]].mean(), 3))
```
<!--output-->
```text
(12000, 24) | churn rate: 0.14
```

### P.3 Step 2: a tested pipeline

**Check the data before modeling** (book, section 4.1). These checks are functions: they run at every training and **stop** the pipeline if something is wrong.

```python
def check_data(df, cfg):
    problems = []
    if df["customer_id"].duplicated().any():
        problems.append("duplicate customer identifiers")
    if not df[cfg["target"]].isin([0, 1]).all():
        problems.append("target is not binary")
    if not df["age"].between(15, 100).all():
        problems.append("age outside [15, 100]")
    if (df["recency_days"] < 0).any() or (df["spend_12m"] < 0).any():
        problems.append("impossible negative values")
    inputs = [c for c in df.columns if c not in cfg["excluded_columns"]]
    forbidden = {"orders_after_target", "true_segment"} & set(inputs)
    if forbidden:
        problems.append(f"forbidden columns among the inputs: {sorted(forbidden)}")
    return problems, inputs

problems, INPUTS = check_data(data, CONFIG)
print("problems detected:", problems or "none", "|", len(INPUTS), "input features")
```
<!--output-->
```text
problems detected: none | 19 input features
```

We also check that **the guardrail works**: a test that never detects anything proves nothing (book, section 4.1).

```python
faulty = data.copy()
faulty.loc[0, "age"] = 250
cheater = data.assign(orders_after_target=data["orders_after_target"])
lax_cfg = {**CONFIG, "excluded_columns": ["customer_id", "churn_90d", "spend_6m"]}      # we "forget" to exclude the two columns
print("impossible age       :", check_data(faulty, CONFIG)[0])
print("leak not excluded    :", check_data(cheater, lax_cfg)[0])
```
<!--output-->
```text
impossible age       : ['age outside [15, 100]']
leak not excluded    : ["forbidden columns among the inputs: ['orders_after_target', 'true_segment']"]
```

The **model pipeline** applies every transformation **inside** the cross-validation and inside the service (Volume III, section 4.1): imputation with missingness indicators, encoding of the categories, then a boosting model.

```python
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics import roc_auc_score, average_precision_score

X, y = data[INPUTS], data[CONFIG["target"]]
CATEGORICAL = ["city", "acquisition_channel", "device", "preferred_category"]
NUMERIC = [c for c in INPUTS if c not in CATEGORICAL]

def make_pipe(model):
    prep = ColumnTransformer([
        ("num", SimpleImputer(strategy="median", add_indicator=True), NUMERIC),
        ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=20), CATEGORICAL)])
    return Pipeline([("prep", prep), ("model", model)])

X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=CONFIG["test_share"], random_state=CONFIG["seed"], stratify=y)
pipe = make_pipe(HistGradientBoostingClassifier(random_state=CONFIG["seed"])).fit(X_tr, y_tr)
p_te = pipe.predict_proba(X_te)[:, 1]
print(f"test AUC = {roc_auc_score(y_te, p_te):.4f} | average precision = {average_precision_score(y_te, p_te):.4f}")
```
<!--output-->
```text
test AUC = 0.8800 | average precision = 0.6105
```

**Model tests** complete the checks on the data: among other things, the pipeline must be **deterministic** (same seed, same scores) and must not fall below a minimum score.

```python
pipe2 = make_pipe(HistGradientBoostingClassifier(random_state=CONFIG["seed"])).fit(X_tr, y_tr)
tests = {
    "determinism (same seed, same scores)": bool(np.allclose(pipe2.predict_proba(X_te)[:, 1], p_te)),
    "AUC above the floor of 0.85": roc_auc_score(y_te, p_te) > 0.85,
    "scores in [0, 1]": bool(((p_te >= 0) & (p_te <= 1)).all()),
    "tolerates a missing value": bool(np.isfinite(pipe.predict_proba(X_te.head(1).assign(average_satisfaction=np.nan))[:, 1]).all()),
}
for name, ok in tests.items():
    print("OK  " if ok else "FAIL", name)
assert all(tests.values())
```
<!--output-->
```text
OK   determinism (same seed, same scores)
OK   AUC above the floor of 0.85
OK   scores in [0, 1]
OK   tolerates a missing value
```

### P.4 Step 3: track the experiments

We do not keep a model "because the notebook said so": we compare candidates and we **record** what we did (book, section 4.5). **MLflow** saves the parameters, the metrics and the model; here, with a temporary SQLite database.

```python
import logging, mlflow, mlflow.sklearn
from mlflow.tracking import MlflowClient
from sklearn.linear_model import LogisticRegression

logging.getLogger("mlflow").setLevel(logging.ERROR)
mlflow.set_tracking_uri(f"sqlite:///{WORK}/mlflow.db")
mlflow.set_experiment("churn")

candidates = {
    "logistic": make_pipe(LogisticRegression(max_iter=2000)),
    "boosting": make_pipe(HistGradientBoostingClassifier(random_state=CONFIG["seed"])),
}
for name, model in candidates.items():
    with mlflow.start_run(run_name=name):
        model.fit(X_tr, y_tr)
        p = model.predict_proba(X_te)[:, 1]
        mlflow.log_param("family", name)
        mlflow.log_param("seed", CONFIG["seed"])
        mlflow.log_metric("auc_test", roc_auc_score(y_te, p))
        mlflow.log_metric("average_precision_test", average_precision_score(y_te, p))
        mlflow.sklearn.log_model(model, name="model", serialization_format="cloudpickle")
runs = mlflow.search_runs(experiment_names=["churn"], order_by=["metrics.auc_test DESC"])
print(runs[["tags.mlflow.runName", "params.family", "metrics.auc_test", "metrics.average_precision_test"]].round(4).to_string(index=False))
```
<!--output-->
```text
tags.mlflow.runName params.family  metrics.auc_test  metrics.average_precision_test
           boosting      boosting            0.8800                          0.6105
           logistic      logistic            0.8527                          0.5519
```

> ⚠️ **Serializing is not harmless.** The `cloudpickle` format chosen here saves the Python object as it is; **loading a file of this type runs the code** it contains. So we load **only models we produced ourselves** or that come from a trusted source. By default, MLflow offers a safer format (`skops`), which refuses the model here because it contains a type it does not know: this refusal is the behavior we want from a cautious tool, and the reason why we name the format explicitly (book, section 4.2).

We **register the best one** in the model registry under a "production" alias. The service will fetch the model through this alias: changing models means moving the alias, and so does rolling back.

```python
client = MlflowClient()
best = runs.iloc[0]["run_id"]
version = mlflow.register_model(f"runs:/{best}/model", "churn_model")
client.set_registered_model_alias("churn_model", "production", version.version)
mv = client.get_model_version_by_alias("churn_model", "production")
print("version in production:", mv.version, '| from the "boosting" run:', mv.run_id == best)
```
<!--output-->
```text
version in production: 1 | from the "boosting" run: True
```

### P.5 Step 4: serve through an API that validates its inputs

The service (book, sections 4.2 and 4.6) loads the model **by alias**, defines an input **schema** (types, bounds) and returns the **version of the model** along with the score. An invalid input is refused with a 422 error: this validation is what protects the owner from an absurd score.

```python
from typing import Literal, Optional
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

class Customer(BaseModel):
    age: int = Field(ge=15, le=100)
    city: str
    acquisition_channel: Literal["Shop", "Website", "Social"]
    device: Optional[Literal["mobile", "pc", "tablet"]] = None
    tenure_months: int = Field(ge=0)
    orders_12m: int = Field(ge=0)
    average_order: Optional[float] = Field(default=None, ge=0)
    spend_12m: float = Field(ge=0)
    recency_days: int = Field(ge=0, le=365)
    returns_12m: int = Field(ge=0)
    average_satisfaction: Optional[float] = Field(default=None, ge=1, le=5)
    support_tickets_12m: int = Field(ge=0)
    loyalty_program: Literal[0, 1]
    promos_received_12m: int = Field(ge=0)
    promo_share: float = Field(ge=0, le=1)
    email_open_rate: float = Field(ge=0, le=1)
    average_delivery_days: Optional[float] = Field(default=None, ge=0)
    preferred_category: Literal["A", "B", "C", "D"]
    area_income: float

prod_model = mlflow.sklearn.load_model("models:/churn_model@production")
app = FastAPI(title="Churn score")

@app.get("/health")
def health():
    return {"status": "ok", "model_version": int(mv.version)}

@app.post("/predict")
def predict(c: Customer):
    row = pd.DataFrame([c.model_dump()])[INPUTS]
    return {"score": round(float(prod_model.predict_proba(row)[0, 1]), 6), "model_version": int(mv.version)}

api = TestClient(app)
print(api.get("/health").json())
```
<!--output-->
```text
{'status': 'ok', 'model_version': 1}
```

We **test the contract** of the API: a valid customer, an invalid customer, a missing optional value, and above all the **parity** with the offline calculation (the service must not compute anything other than what the notebook computes).

```python
example = X_te.iloc[0].to_dict()
example = {k: (None if isinstance(v, float) and np.isnan(v) else (v.item() if hasattr(v, "item") else v)) for k, v in example.items()}
resp = api.post("/predict", json=example)
print("valid customer     :", resp.status_code, resp.json())
print("offline parity     :", abs(resp.json()["score"] - float(pipe.predict_proba(X_te.iloc[[0]])[0, 1])) < 1e-4)

invalid = {**example, "age": 250, "acquisition_channel": "Other"}
r = api.post("/predict", json=invalid)
print("invalid customer   :", r.status_code, "| fields refused:", sorted(e["loc"][-1] for e in r.json()["detail"]))

no_satisfaction = {**example, "average_satisfaction": None}
print("missing value      :", api.post("/predict", json=no_satisfaction).status_code)
```
<!--output-->
```text
valid customer     : 200 {'score': 0.017973, 'model_version': 1}
offline parity     : True
invalid customer   : 422 | fields refused: ['acquisition_channel', 'age']
missing value      : 200
```

### P.6 Step 5: log and monitor

A model in production has to be **watched**: we log each prediction, then we compare what the model sees today with what it saw in training (book, sections 4.3 and 4.7). Let us simulate **eight weeks** of operation. The customers of each week are drawn from the test set; from week 5 on, a **promotion campaign** changes the clientele: we oversample customers who are very sensitive to promotions and not very satisfied (this is a **feature drift**, also called covariate drift: the customers change, not the rule that links their characteristics to churn).

```python
rng = np.random.default_rng(CONFIG["seed"])
base = X_te.copy()
base["actual"] = y_te.to_numpy()

def week(i, n=500):
    weights = np.ones(len(base))
    if i >= 5:                                             # promotion campaign from week 5 on
        intensity = 1 + 2.5 * (i - 4) / 4
        weights = np.exp(intensity * (2.0 * (base["promo_share"].to_numpy() - 0.3) - 0.6 * (np.nan_to_num(base["average_satisfaction"].to_numpy(), nan=3.5) - 3.5)))
    idx = rng.choice(len(base), n, replace=False if i < 5 else True, p=weights / weights.sum())
    return base.iloc[idx].copy().assign(week=i)

log = pd.concat([week(i) for i in range(1, 9)], ignore_index=True)
log["score"] = pipe.predict_proba(log[INPUTS])[:, 1]
print(log.groupby("week")[["promo_share", "score"]].mean().round(3).T.to_string())
```
<!--output-->
```text
week             1      2      3      4      5      6      7      8
promo_share  0.274  0.289  0.300  0.274  0.572  0.684  0.748  0.799
score        0.127  0.130  0.134  0.132  0.188  0.233  0.249  0.311
```

To **measure** the drift of a feature, we use the **population stability index** (PSI), written by hand: we cut the feature into bins based on the **training** set, then we compare the proportions observed today with yesterday's.

$$\text{PSI}=\sum_{k}(a_k-e_k)\ln\frac{a_k}{e_k}$$

where $e_k$ is the expected share (training) in bin $k$ and $a_k$ the current share. The usual rule: below 0.1, stable; from 0.1 to 0.25, to be watched; above 0.25, marked drift.

```python
def psi(expected, current, bins=10):
    expected, current = np.asarray(expected, float), np.asarray(current, float)
    edges = np.unique(np.quantile(expected[~np.isnan(expected)], np.linspace(0, 1, bins + 1)))
    edges[0], edges[-1] = -np.inf, np.inf
    e = np.histogram(expected[~np.isnan(expected)], edges)[0] / np.sum(~np.isnan(expected))
    a = np.histogram(current[~np.isnan(current)], edges)[0] / np.sum(~np.isnan(current))
    e, a = np.clip(e, 1e-4, None), np.clip(a, 1e-4, None)
    return float(np.sum((a - e) * np.log(a / e)))

watched = ["promo_share", "average_satisfaction", "recency_days", "orders_12m", "age", "spend_12m"]
table = pd.DataFrame({f"w{i}": {v: psi(X_tr[v], log.loc[log.week == i, v]) for v in watched} for i in range(1, 9)})
scores_tr = pipe.predict_proba(X_tr)[:, 1]
table.loc["model score"] = [psi(scores_tr, log.loc[log.week == i, "score"]) for i in range(1, 9)]
print(table.round(3).to_string())
```
<!--output-->
```text
                         w1     w2     w3     w4     w5     w6     w7     w8
promo_share           0.017  0.031  0.026  0.009  0.963  1.864  2.812  4.083
average_satisfaction  0.011  0.009  0.020  0.009  0.539  1.191  1.724  3.016
recency_days          0.014  0.007  0.003  0.022  0.064  0.118  0.201  0.462
orders_12m            0.010  0.011  0.008  0.013  0.091  0.077  0.146  0.229
age                   0.025  0.021  0.025  0.009  0.169  0.449  0.515  0.992
spend_12m             0.013  0.031  0.020  0.030  0.170  0.296  0.421  0.601
model score           0.009  0.026  0.030  0.048  0.229  0.357  0.604  0.910
```

An **alert rule** turns these numbers into action: here, we raise an alert if the PSI of at least **two** features, or that of the **score**, exceeds the threshold in the configuration.

```python
def alert(column, threshold=CONFIG["psi_alert_threshold"]):
    v = table.drop(index="model score")[column]
    return bool((v > threshold).sum() >= 2 or table.loc["model score", column] > threshold)

state = pd.DataFrame({"week": range(1, 9), "alert": [alert(f"w{i}") for i in range(1, 9)]})
print(state.T.to_string(header=False))
print("first alert in week:", int(state.loc[state["alert"], "week"].min()) if state["alert"].any() else "none")
```
<!--output-->
```text
week       1      2      3      4     5     6     7     8
alert  False  False  False  False  True  True  True  True
first alert in week: 5
```

### P.7 Step 6: does the drift damage the performance?

A drift alert is **not** a performance alert (book, section 4.7). The labels (did the customer leave?) arrive only **after 90 days**: in the meantime, we are blind. Once the labels are known, we can measure.

```python
perf = log.groupby("week").apply(lambda g: pd.Series({"AUC": roc_auc_score(g["actual"], g["score"]), "churn rate": g["actual"].mean(), "mean score": g["score"].mean()}))
print(perf.round(3).T.to_string())
```
<!--output-->
```text
week            1      2      3      4      5      6      7      8
AUC         0.875  0.908  0.863  0.853  0.779  0.811  0.830  0.823
churn rate  0.138  0.140  0.158  0.154  0.212  0.274  0.254  0.304
mean score  0.127  0.130  0.134  0.132  0.188  0.233  0.249  0.311
```

In our simulation, the drift is a pure **feature drift**: the customers change, but the relationship between their characteristics and churn stays the same. Two findings, both instructive:

- **The AUC falls** (about 0.875 on average over weeks 1 to 4, about 0.81 over weeks 5 to 8) **although the rule has not changed**. The clientele has become more homogeneous (many customers sensitive to promotions) and is simply **harder to rank**: the AUC depends on the population on which it is measured, and cannot be compared from one population to another.
- **The calibration holds**: the observed churn rate follows the mean score (for example 0.304 observed for 0.311 predicted in week 8). The model does not get the level "wrong"; there are just more customers at risk.

So a fall in AUC is **not** in itself proof that the model is broken. Let us now look at the situation where **the rule itself changes** (concept drift): from week 5 on, customers who are sensitive to promotions leave **more than the model expects** (simulation: their actual probability of churn is multiplied by two).

```python
rng2 = np.random.default_rng(11)
j2 = log.copy()
sensitive = (j2["promo_share"] > 0.5) & (j2["loyalty_program"] == 0)
doubled = (j2["week"] >= 5) & sensitive
p_actual = np.clip(j2["score"].to_numpy() * np.where(doubled, 2.0, 1.0), 0, 0.98)
j2["actual_concept"] = np.where(j2["week"] >= 5, rng2.binomial(1, p_actual), j2["actual"])
perf2 = j2.groupby("week").apply(lambda g: pd.Series({"AUC": roc_auc_score(g["actual_concept"], g["score"]), "gap (observed - predicted)": g["actual_concept"].mean() - g["score"].mean()}))
print(perf2.round(3).T.to_string())
```
<!--output-->
```text
week                            1      2      3      4      5      6      7      8
AUC                         0.875  0.908  0.863  0.853  0.917  0.932  0.934  0.952
gap (observed - predicted)  0.011  0.010  0.024  0.022  0.098  0.129  0.123  0.127
```


In this scenario, the AUC **signals nothing**: it even rises (from 0.85-0.91 in weeks 1 to 4 to 0.92-0.95 afterward). Most of this rise comes from our simulation: from week 5 on, the labels are drawn from the model's own scores, which therefore rank well by construction (an AUC of about 0.90 even without the doubling); the doubling, which widens the gap between the sensitive customers and the others, does the rest. Only the **gap between the observed rate and the mean score** (the calibration defect, Volume III, section 5.2) reveals the problem: it goes from about 0.01-0.02 to about 0.10-0.13. Hence the practical rule: monitor **both** the drift of the inputs (immediate, without labels) and the **calibration** as soon as the labels arrive; the AUC alone can reassure wrongly just as it can alarm wrongly.

**Retraining.** Once the decision is made, we retrain on a **recent window**, we compare the candidate with the old model on **recent** data, and we promote the candidate only if it is better (**promotion gate**).

```python
recent = j2[j2["week"].between(5, 6)]
to_retrain = recent.drop(columns=["actual", "score", "week", "actual_concept"])
new = make_pipe(HistGradientBoostingClassifier(random_state=CONFIG["seed"], max_iter=60)).fit(pd.concat([X_tr, to_retrain]), pd.concat([y_tr, recent["actual_concept"]]))
eval_ = j2[j2["week"].between(7, 8)]
old_auc = roc_auc_score(eval_["actual_concept"], pipe.predict_proba(eval_[INPUTS])[:, 1])
new_auc = roc_auc_score(eval_["actual_concept"], new.predict_proba(eval_[INPUTS])[:, 1])
print(f"weeks 7-8: AUC of the old model {old_auc:.4f} | of the candidate {new_auc:.4f}")
print("promote the candidate:", "YES" if new_auc > old_auc + 0.005 else "NO (gain too small)")
```
<!--output-->
```text
weeks 7-8: AUC of the old model 0.9439 | of the candidate 0.9381
promote the candidate: NO (gain too small)
```


The gate refuses the promotion: the candidate, trained with few recent data, **does no better** than the old model (its AUC is even slightly lower). The comparison actually favored it: our weeks are drawn from the same 3,000 customers, and 822 of the 1,000 rows of weeks 7-8 concern customers it had already met in weeks 5-6. On the other 178, it does no better either (0.881 against 0.892). In real life, always evaluate a retrained model on customers it has not seen (book, section 4.7). But the real problem in this scenario is a **calibration defect**, and there is a remedy far cheaper than retraining: **recalibrate** the scores of the old model on the recent data (Platt scaling, Volume III, section 5.2).

```python
from sklearn.linear_model import LogisticRegression as LR

def logit(p):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return np.log(p / (1 - p)).reshape(-1, 1)

platt = LR(C=1e6).fit(logit(recent["score"].to_numpy()), recent["actual_concept"])
s78 = eval_["score"].to_numpy()
recal = platt.predict_proba(logit(s78))[:, 1]
print(f"weeks 7-8: observed rate {eval_['actual_concept'].mean():.3f} | mean score before {s78.mean():.3f} | after recalibration {recal.mean():.3f}")
print(f"AUC before {roc_auc_score(eval_['actual_concept'], s78):.4f} | after {roc_auc_score(eval_['actual_concept'], recal):.4f}  (the ranking does not change: the transformation is increasing)")
```
<!--output-->
```text
weeks 7-8: observed rate 0.405 | mean score before 0.280 | after recalibration 0.404
AUC before 0.9439 | after 0.9439  (the ranking does not change: the transformation is increasing)
```

Recalibration brings the mean score back to the level of the observed rate **without touching the ranking**: it is the first answer to try when only the calibration drifts. It still has to go through the same promotion gate, and it is versioned like a model.

### P.8 Step 7: automate

It must be possible to **replay** everything above **without intervention**. We write it as commands and configuration files. They are **not executed here** (neither Docker nor a continuous integration service is available in our environment); each line is explained in the book, sections 4.4 and 4.6.

```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY service/ service/
ENV MODEL_ALIAS=production
EXPOSE 8000
CMD ["uvicorn", "service.app:app", "--host", "0.0.0.0", "--port", "8000"]
```

```yaml
# .github/workflows/ci.yml: on every change, test before being allowed to deliver
name: ci
on: [push, pull_request]
jobs:
  tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.13" }
      - run: pip install -r requirements.txt
      - run: pytest -q                       # tests of the data, the model and the API contract
```

### P.9 Step 8: the go-live report

We finish with a **decision list** (go / no-go), generated from the results: putting a model into production is justified by written criteria, not by a feeling.

```python
criteria = {
    "data validated (no problem detected)": not problems,
    "model tests passed": all(tests.values()),
    "test AUC above 0.85": roc_auc_score(y_te, p_te) > 0.85,
    "API: invalid input refused (422)": r.status_code == 422,
    "API: parity with the offline calculation": abs(resp.json()["score"] - float(pipe.predict_proba(X_te.iloc[[0]])[0, 1])) < 1e-4,
    'model registered under the "production" alias': mv.aliases == ["production"] or "production" in mv.aliases,
    "monitoring: the alert rule detects the simulated drift (week 5)": bool(state["alert"].any()) and int(state.loc[state["alert"], "week"].min()) == 5,
}
for name, ok in criteria.items():
    print("OK    " if ok else "REVIEW", name)
print("\nDecision:", "GO for production" if all(criteria.values()) else "NO-GO")
```
<!--output-->
```text
OK     data validated (no problem detected)
OK     model tests passed
OK     test AUC above 0.85
OK     API: invalid input refused (422)
OK     API: parity with the offline calculation
OK     model registered under the "production" alias
OK     monitoring: the alert rule detects the simulated drift (week 5)

Decision: GO for production
```

> ✅ **Key takeaways.** A model in production is **a tested pipeline, a versioned model, an API that validates, monitoring that watches and a way to roll back**. The model is only one of the building blocks; most failures come from elsewhere: data that change, invalid inputs, a new version that was not tested, labels that arrive too late.

### P.10 The limits of the study

- **A simulated production.** The "eight weeks" are drawn (with replacement from week 5 on) from the 3,000 customers of the test set; the drift is manufactured. In real production, drift is less clear-cut and its causes have to be found (a change in data collection, the season, a campaign, a faulty sensor).
- **No real service.** The API is tested **in memory** (`TestClient`): we did not measure its behavior under load, nor its security (authentication, rate limiting), nor the containerized deployment.
- **No orchestration.** Retraining is triggered by hand in this project; an orchestrator (book, section 4.4) would trigger it when a criterion is met.
- **An assumed decision threshold.** The threshold of 0.20 in the configuration was not optimized: it depends on the real costs of customer relations (Volume III, section 4.3.5).
- **Fairness and privacy are not treated here**: a churn score used to target customers raises these questions (Volume III, section 5.4; chapter 5 of this volume, section 5.4).

## Self-assessment

**How to use it.** Answer out loud or in writing **before** reading the solution, in one or two sentences. The sections to reread are given in the answers. Thirty-five correct answers out of forty are the sign of a volume well learned; the questions on the optional parts (➕ 1.6, 2.5, 3.3, 4.4 to 4.7, 5.4, 6 and 7) count only if you have read them.

### Deep learning (chapter 1)

1. How many parameters does a dense network 784 → 128 → 10 have (biases included)?
2. Why is a neuron with a sigmoid output, trained with the logistic loss, "a logistic regression"?
3. A convolutional layer takes a 28 × 28 image with one channel and applies 8 filters of size 3 × 3 without padding. How many parameters does it have, and what is the size of the output map?
4. Why do gradients vanish in a deep network with sigmoid activations? Give an order of magnitude for 10 layers, and two remedies.
5. For a sigmoid neuron and the logistic loss, what is the gradient of the loss with respect to the pre-activation $z$ when the predicted probability is 0.8 and the label is 1?
6. Your network has a training loss that keeps falling and a validation loss that starts rising again. What is your diagnosis, and what can you do about it?
7. What does the forget gate of an LSTM do, and which problem of the simple recurrent network does the LSTM reduce?
8. On the customer table (churn), the network gets an AUC of 0.869 and boosting 0.896. What do you conclude, and what must you check before generalizing?

### NLP and language models (chapter 2)

9. Compute the TF-IDF weight ($\text{tf}\cdot\ln\frac N{\text{df}}$) of a word that appears twice in a review and in only one of the three reviews of the corpus.
10. What is the cosine between the count vectors $(1,0,1)$ and $(1,1,0)$?
11. A sentiment classifier gets 94% on a test cast in the same mold as the training data. Why can this figure mislead, and how do you check it?
12. Why do we divide the attention scores by $\sqrt{d_k}$? What is the standard deviation of the raw scores if $d_k=64$ and the components are independent with variance 1?
13. Roughly how many parameters does a transformer block of dimension $d=256$ have (order of magnitude $12\,d^2$)?
14. Why does attention cost "the square of the length", and what happens to the cost when we double the length of the sequence?
15. What does the temperature do in decoding? Give the probabilities of $\text{softmax}(2,1,0)$ at $T=1$ and at $T=0.5$.
16. A RAG system gives a false answer with confidence. Which links do you examine, and in which order?

### Big data and distributed computing (chapter 3)

17. What is the maximum speedup of a program 90% of whose time can be parallelized, on 10 machines and then on an infinite number?
18. Name three situations in which we should **not** distribute the computation.
19. Why can a mean not simply be combined as a "mean of means" in a MapReduce, and how do you rewrite it?
20. What is key skew in a join or a group-by, and how does salting correct it?
21. What is lazy evaluation in Spark, and what does an `Exchange` in a plan tell you?
22. A message consumer offers the "at least once" guarantee. What must the processing do for the result to stay correct?

### MLOps (chapter 4)

23. A service receives 50 requests per second and each request takes 0.2 s on average. How many requests are in progress on average (Little's law)?
24. Why should a model serialized with `pickle` be loaded only from a trusted source?
25. What is training-serving skew? Give an example that crashes no program.
26. What is the difference between a shadow deployment and a canary deployment?
27. Compute the PSI for a feature whose expected distribution is (0.5, 0.5) and whose observed distribution is (0.3, 0.7).
28. Tell feature drift from concept drift: which indicator detects each one?
29. Why can an estimate of performance without labels be blind? Quote the case seen in the chapter.
30. How do you go back to the previous version of a model in less than a minute?

### Data engineering (chapter 5)

31. A file has 19,700 rows, including 1,700 duplicates and 782 rejects. How many clean rows do you expect, and why is this "equation" a test?
32. Why does replaying a batch inflate the table with a simple append, and not with a merge (*upsert*)?
33. How many pairs would have to be compared for 5,000 customers without blocking? What is blocking for?
34. Why does a fingerprint of the email address (SHA-256 without a key) not protect people? What should you do instead?
35. Name four dimensions of data quality and, for two of them, a rule written as a small function.

### Cloud platforms (chapter 6)

36. Two components with 99.9% availability in series, then the same component doubled (in parallel): what availability does each architecture give?
37. A reserved machine costs 60% of the on-demand rate, whether you use the machine or not. From what usage rate does the reservation pay off?
38. Why can egress fees change the choice of a provider?

### Demo applications (chapter 7)

39. A Streamlit application retrains a model on every click. What is the cause, and how do you fix it?
40. When should the application be replaced with an API?

## Solutions to the questions

For the numerical questions, let us **compute** rather than trust our memory.

```python
import numpy as np

print("Q1  parameters:", 784 * 128 + 128 + 128 * 10 + 10)
print("Q3  filters:   ", 8 * (3 * 3 * 1) + 8, "parameters; map", 28 - 3 + 1, "x", 28 - 3 + 1)
print("Q4  0.25^10 =", f"{0.25**10:.2e}")
print("Q5  p - y =", round(0.8 - 1, 1))
print("Q9  TF-IDF =", round(2 * np.log(3 / 1), 3))
a, b = np.array([1, 0, 1]), np.array([1, 1, 0])
print("Q10 cosine =", round(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)), 2))
print("Q12 standard deviation of the scores =", np.sqrt(64))
print("Q13 12 d^2 =", 12 * 256**2)
softmax = lambda z, T: np.round(np.exp(np.array(z) / T) / np.exp(np.array(z) / T).sum(), 3)
print("Q15 T=1:", softmax([2, 1, 0], 1), " T=0.5:", softmax([2, 1, 0], 0.5))
print("Q17 Amdahl:", round(1 / (0.1 + 0.9 / 10), 2), "on 10; ceiling", 1 / 0.1)
print("Q23 Little: L =", 50 * 0.2)
ps, qs = np.array([0.5, 0.5]), np.array([0.3, 0.7])
print("Q27 PSI =", round(float(((qs - ps) * np.log(qs / ps)).sum()), 4))
print("Q31 clean rows =", 19700 - 1700 - 782)
print("Q33 pairs =", 5000 * 4999 // 2)
print("Q36 series =", round(0.999 * 0.999 * 100, 4), "%; parallel =", round((1 - 0.001**2) * 100, 4), "%")
```
<!--output-->
```text
Q1  parameters: 101770
Q3  filters:    80 parameters; map 26 x 26
Q4  0.25^10 = 9.54e-07
Q5  p - y = -0.2
Q9  TF-IDF = 2.197
Q10 cosine = 0.5
Q12 standard deviation of the scores = 8.0
Q13 12 d^2 = 786432
Q15 T=1: [0.665 0.245 0.09 ]  T=0.5: [0.867 0.117 0.016]
Q17 Amdahl: 5.26 on 10; ceiling 10.0
Q23 Little: L = 10.0
Q27 PSI = 0.1695
Q31 clean rows = 17218
Q33 pairs = 12497500
Q36 series = 99.8001 %; parallel = 99.9999 %
```

**1.** $784\times128+128+128\times10+10=101{,}770$ (code above): one weight matrix and one bias vector per layer. (1.1.3)

**2.** A neuron computes $\sigma(w\cdot x+b)$, exactly the form of logistic regression, and the logistic loss is the same: only the **algorithm** changes (gradient descent rather than a dedicated solver). (1.1.1, 1.1.4)

**3.** $8\times(3\times3\times1)+8=80$ parameters, whatever the size of the image; the output map measures $28-3+1=26$ by 26 (per filter). The **sharing** of the filters explains this low count. (1.2.2, 1.2.4)

**4.** The derivative of the sigmoid is at most 0.25; multiplied across 10 layers, it gives at best $0.25^{10}\approx10^{-6}$: the first layers hardly learn any more. Remedies: **ReLU** (derivative of 1 for positive values), **He initialization**, normalization, residual connections. (1.1.6)

**5.** For the sigmoid and the logistic loss, $\partial L/\partial z=p-y=0.8-1=-0.2$: the gradient is the difference between the probability and the label, with no unwanted factor. (1.1.5)

**6.** **Overfitting.** What you can do: **early stopping**, **weight decay**, **dropout**, a smaller network, data **augmentation**, more data; judge over **several seeds**, not on a single run. (1.1.8)

**7.** At each step, the forget gate decides what fraction of the cell's memory is **kept**. By letting the signal through almost intact, the LSTM reduces the **vanishing of the gradient over time** in the simple recurrent network. (1.3.2, 1.3.3)

**8.** On this table, **boosting does better** (0.896 against 0.869): the network is not the right default tool for tabular data of this size. Before generalizing, **repeat over several seeds and splits**, compare with a **paired test**, and check that the network was tuned as seriously as the boosting model. (1.6.3)

**9.** $\text{tf}\cdot\ln(N/\text{df})=2\ln3\approx2.197$ (code above): a word that is rare in the corpus weighs more than a word found everywhere, for which $\ln(N/N)=0$. (2.1.3)

**10.** Dot product 1; norms $\sqrt2$ each; cosine $=1/2=0.5$. (2.1.3)

**11.** A test **cast in the same mold** (same templates, same turns of phrase) measures mostly the memorization of the template. We need a test **written by hand, outside the templates**: in the chapter, the same method falls from 94.1% to 58.3%. (2.1.4, 2.1.5)

**12.** The dot product of two random vectors of dimension $d_k$ has a variance equal to $d_k$; without the division, the softmax **saturates** (one probability close to 1) and the gradients collapse. Standard deviation for $d_k=64$: $\sqrt{64}=8$. (2.2.3)

**13.** About $12\times256^2=786{,}432$ parameters: $4d^2$ for the attention (queries, keys, values, output) and $8d^2$ for the feed-forward network that follows it, with an expansion factor of 4. (2.2.5)

**14.** Each token is compared with **all** the others: $n^2$ scores. Doubling the length therefore multiplies the cost by **four**. (2.2.6)

**15.** The temperature **divides the logits** before the softmax: when it is low, it concentrates the mass on the most probable token; when it is high, it spreads it out. Results above: at $T=1$, $(0.665,\ 0.245,\ 0.090)$; at $T=0.5$, the top of the distribution climbs to $0.867$. (2.3.4)

**16.** From start to finish: **retrieval** (are the right passages found?), then **the context supplied** (is it complete, free of contradictions?), then **generation** (does the answer stay faithful to the passages?), with citations for checking. One faulty link gives an answer that is false and confident. (2.5.3)

**17.** $S(10)=1/(0.1+0.09)\approx5.26$; ceiling $1/(1-p)=10$ whatever the number of machines, and the cost of the shuffle lowers these values further. (3.1.5)

**18.** When the data **fit in the memory** of one machine, when the **coordination time** exceeds the gain, when an **SQL query on a Parquet file** with DuckDB answers in seconds, when the team does not have the means to **operate** a cluster. (3.1.10, 3.2.11)

**19.** The mean is not **associative**: the mean of the means of groups of different sizes is wrong. We combine **sums and counts**: each partition returns $(\text{sum},\text{count})$, then we divide at the end. (3.1.4)

**20.** A few keys gather a large share of the rows: one partition works much harder than the others and slows everything down. **Salting** adds a random suffix to the key, spreads the hot key over several partitions, then recombines. (3.2.9)

**21.** **Transformations** compute nothing; they build a plan, which only an **action** triggers. An `Exchange` marks a **shuffle**: data travel between machines, and this is where performance is paid for. (3.2.3, 3.2.4)

**22.** Be **idempotent**: processing the same message twice must not change the result (message key, merge rather than append). (3.3.3, 5.1.7)

**23.** $L=\lambda W=50\times0.2=10$ requests in progress on average: enough to size the number of processes. (4.2)

**24.** Loading a `pickle` file **runs code** chosen by its author: a booby-trapped file takes control of the machine. Load only files from a source you control, or prefer a format that runs nothing (ONNX, declared formats). (4.2, 4.5)

**25.** The data seen by the service are not prepared as they were in training. Example from the chapter: a **unit error** in one input crashes nothing but makes the AUC fall from 0.867 to 0.538 without any visible error. (4.1)

**26.** In **shadow** mode, the new version receives the same requests but **its answers are not used**: we compare without risk. In **canary** mode, a small fraction of the real traffic is served by the new version: we **measure** before widening. (4.2)

**27.** $\sum(q-p)\ln(q/p)=0.1695$ (code above), that is, between 0.1 and 0.25: a **moderate** change by the usual convention. (4.7)

**28.** **Feature drift**: the distribution of the inputs changes; the **PSI** or the Kolmogorov-Smirnov test spots it. **Concept drift**: the link between inputs and outcome changes while the inputs stay the same (PSI below 0.03 in the chapter); only the **performance** or the **calibration gap** spots it. (4.7, project P.7)

**29.** The estimate rests on the assumption that **the link between the features and the target has not changed**: if the concept drifts, it stays wrongly confident. In the chapter: 63% announced, 10% real. (4.3)

**30.** The service loads the model through an **alias** ("production") of the registry: rolling back means **moving the alias** to the previous version, without redeploying the code. (4.2, 4.5)

**31.** $19{,}700-1{,}700-782=17{,}218$ clean orders (code above). Every row read must end up **somewhere** (clean, duplicate, rejected): if the equation does not balance, the pipeline is losing or inventing rows in silence. (5.1.4)

**32.** A simple append **copies** the rows of the replayed batch again (17,218 → 23,111 in the chapter). A **merge** identifies the row by its key: the existing row is replaced, nothing is duplicated. (5.1.7)

**33.** $5{,}000\times4{,}999/2=12{,}497{,}500$ pairs, that is, about 12.5 million. **Blocking** compares only the records that share a key (in the chapter: same first name, same city, same signup date): 828 pairs, for a recall that must be **measured**. (5.3.5)

**34.** A fingerprint without a key can be **recovered with a dictionary**: hash the possible addresses and compare (4,200 addresses recovered out of 4,200 in the chapter). We need a **secret key** (HMAC), stored separately, and we must remember that **quasi-identifiers** re-identify. (5.4.5)

**35.** For example: **completeness**, **validity**, **uniqueness**, **consistency**, **accuracy**, **freshness**. A validity rule: `def valid_age(x): return 18 <= x <= 110`; a uniqueness rule: `def unique_ids(df): return df["id"].is_unique`. (5.2.2, 5.2.3)

**36.** In series: $0.999^2=99.8001\%$, **less** than each link; in parallel (redundancy whose failover works correctly): $1-0.001^2=99.9999\%$. A single link caps the whole. (6.1.4)

**37.** We pay $0.6$ for every hour of the year, used or not; on demand, we pay 1 per hour of use, that is, $u$ per hour of the year if the machine is used a fraction $u$ of the time: the reservation pays off as soon as $u>60\%$. With the invented prices of the chapter, the threshold is 62.5%. (6.3.1)

**38.** We pay for data **going out** (and not for data coming in): when the outgoing volumes are large, these fees can amount to **ten times** the compute, and make migration expensive (**data gravity**). (6.1.6, 6.3.3)

**39.** Streamlit **reruns the script** at each interaction: without a cache, the training is done again on every click. We put it in a function decorated with `cache_resource` (or `cache_data` for data) so that we pay for it only once. (7.2.1, 7.2.4)

**40.** When **another program** has to call the model, when **several teams** share it, when the model is **versioned** or there is an **availability requirement**: an application is made for a human, an API for programs. (7.4.9, 4.6)

## Your self-assessment grid

For each line: **I can explain it** / **I can do it** / **to review**.

| Skill | Where to work on it again |
|---|---|
| Compute a backpropagation, count parameters | 1.1 |
| Tune the optimizer and the regularization, judge over several seeds | 1.1.7, 1.1.8 |
| Explain convolution, pooling, recurrence, LSTM | 1.2, 1.3 |
| Compare a network with a baseline on a table | 1.6 |
| Represent a text and build a solid baseline | 2.1 |
| Compute attention, describe a transformer | 2.2 |
| Tune a decoding, know the limits of language models | 2.3 |
| Build and evaluate a RAG, an agent | 2.5 |
| Decide whether to distribute, put a bound on a gain | 3.1 |
| Read a Spark plan, handle skew and small files | 3.2 |
| Tell batch from stream, write idempotent processing | 3.3 |
| Make a model reproducible, test it, serve it | 4.1, 4.2 |
| Monitor, tune alerts, measure drift | 4.3, 4.7 |
| Orchestrate, track runs, automate delivery | 4.4, 4.5, 4.6 |
| Design a replayable ETL and measure its quality | 5.1, 5.2 |
| Reconcile records, protect people | 5.3, 5.4 |
| Reason about costs and security in the cloud | 6 |
| Design, test and publish a demo application | 7 |
| Deploy and monitor a model end to end | Volume project |
