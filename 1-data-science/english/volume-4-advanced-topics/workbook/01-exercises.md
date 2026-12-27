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

```python hide
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import style
from style import AQUA, BLUE, INK2, MUTED, ORANGE, RED, VIOLET
style.setup()
def NUM(key, value):
    print("NUM", key, value)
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

```python hide
NUM("c_a11_loss", loss); NUM("c_a11_gap", gap)
NUM("c_a11_loss2", forward_backward(theta - 0.5 * grad, x, y)[0])
```
<!--output-->
```text
NUM c_a11_loss 0.16180352135588003
NUM c_a11_gap 4.109447504507813e-11
NUM c_a11_loss2 0.13625247965356255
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

```python hide
for key, col in [("sgd", "SGD"), ("mom", "SGD + momentum"), ("adam", "Adam")]:
    NUM(f"c_a12_{key}_min", tab[col].min()); NUM(f"c_a12_{key}_max", tab[col].max())
```
<!--output-->
```text
NUM c_a12_sgd_min 0.171
NUM c_a12_sgd_max 0.916
NUM c_a12_mom_min 0.67
NUM c_a12_mom_max 0.92
NUM c_a12_adam_min 0.768
NUM c_a12_adam_max 0.917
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

```python hide
for key, name in [("none", "nothing"), ("wd", "weight penalty"), ("es", "early stopping")]:
    for j, c in enumerate(["ep", "tr", "va", "te"]): NUM(f"c_a13_{key}_{c}", results[name][j])
```
<!--output-->
```text
NUM c_a13_none_ep 40
NUM c_a13_none_tr 1.0
NUM c_a13_none_va 0.885
NUM c_a13_none_te 0.8895
NUM c_a13_wd_ep 40
NUM c_a13_wd_tr 1.0
NUM c_a13_wd_va 0.874
NUM c_a13_wd_te 0.883
NUM c_a13_es_ep 14
NUM c_a13_es_tr 0.977
NUM c_a13_es_va 0.889
NUM c_a13_es_te 0.876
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

```python hide
NUM("c_a14_ok", bool(np.allclose(convolution(digit, V), ref, atol=1e-5)))
fig, axs = plt.subplots(1, 3, figsize=(7.8, 2.7))
for ax, im, t in zip(axs, [digit, convolution(digit, V), convolution(digit, H)], ["digit", "vertical edges", "horizontal edges"]):
    ax.imshow(im, cmap="gray_r" if t == "digit" else "RdBu_r"); ax.set_title(t, fontsize=9, color=INK2); ax.axis("off")
style.save(fig, "ch01-workbook-convolution.png")
```
<!--output-->
```text
NUM c_a14_ok True
figure: ch01-workbook-convolution.png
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

```python hide
for key, name in [("without", "without augmentation"), ("with", "with augmentation")]:
    NUM(f"c_a15_{key}_te", rows[name][0]); NUM(f"c_a15_{key}_shift", rows[name][1])
```
<!--output-->
```text
NUM c_a15_without_te 0.9025
NUM c_a15_without_shift 0.5325
NUM c_a15_with_te 0.9435
NUM c_a15_with_shift 0.8735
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

```python hide
for (n, W), v in res.items(): NUM(f"c_a16_{n.lower()}_{W}_mae", np.mean([a[1] for a in v])); NUM(f"c_a16_{n.lower()}_{W}_p", v[0][0])
```
<!--output-->
```text
NUM c_a16_lstm_7_mae 21.36085588237824
NUM c_a16_lstm_7_p 1729
NUM c_a16_lstm_28_mae 21.40412031786666
NUM c_a16_lstm_28_p 1729
NUM c_a16_gru_7_mae 21.028099986516644
NUM c_a16_gru_7_p 1409
NUM c_a16_gru_28_mae 20.84255118044974
NUM c_a16_gru_28_p 1409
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

```python hide
for ang, (a, b) in tab.items(): NUM(f"c_a17_{ang}_raw", a); NUM(f"c_a17_{ang}_fixed", b)
```
<!--output-->
```text
NUM c_a17_0_raw 0.041097818709120076
NUM c_a17_0_fixed 0.041097818709120076
NUM c_a17_5_raw 0.08217185507425233
NUM c_a17_5_fixed 0.041097818709120076
NUM c_a17_10_raw 1.0
NUM c_a17_10_fixed 0.1557820663128882
NUM c_a17_15_raw 1.0
NUM c_a17_15_fixed 0.23457747130692336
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

```python hide
for n, (a, b) in score.items(): NUM(f"c_a18_{n}_hgb", a); NUM(f"c_a18_{n}_mlp", b); NUM(f"c_a18_{n}_gap", a - b)
```
<!--output-->
```text
NUM c_a18_500_hgb 0.8439070534722717
NUM c_a18_500_mlp 0.8276802174386781
NUM c_a18_500_gap 0.01622683603359354
NUM c_a18_1500_hgb 0.8712816904143461
NUM c_a18_1500_mlp 0.8505207721686876
NUM c_a18_1500_gap 0.02076091824565851
NUM c_a18_4500_hgb 0.8833748366759475
NUM c_a18_4500_mlp 0.8679796086510659
NUM c_a18_4500_gap 0.01539522802488158
NUM c_a18_9000_hgb 0.8950888584561867
NUM c_a18_9000_mlp 0.87434982463181
NUM c_a18_9000_gap 0.020739033824376696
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

```python hide
zz = np.array([2.0, 1.0, 0.0]); pp = np.exp(zz) / np.exp(zz).sum()
for k in range(3): NUM(f"c_e11_p{k}", pp[k])
NUM("c_e11_L", -np.log(pp[0])); NUM("c_e11_g0", pp[0] - 1); NUM("c_e11_g1", pp[1]); NUM("c_e11_g2", pp[2])
tz = torch.tensor(zz, requires_grad=True); nn.functional.cross_entropy(tz[None], torch.tensor([0])).backward()
NUM("c_e11_ok", bool(np.allclose(tz.grad.numpy(), [pp[0] - 1, pp[1], pp[2]])))
```
<!--output-->
```text
NUM c_e11_p0 0.6652409557748219
NUM c_e11_p1 0.24472847105479764
NUM c_e11_p2 0.09003057317038046
NUM c_e11_L 0.4076059644443803
NUM c_e11_g0 -0.3347590442251781
NUM c_e11_g1 0.24472847105479764
NUM c_e11_g2 0.09003057317038046
NUM c_e11_ok True
```

(a) $p_k=e^{z_k}/\sum_j e^{z_j}$: $\mathbf p=(0.6652,\ 0.2447,\ 0.0900)$. (b) $L=-\ln p_1=0.4076$. (c) With $L=-z_1+\ln\sum_j e^{z_j}$, the derivative with respect to $z_k$ is $-y_k+e^{z_k}/\sum_j e^{z_j}=p_k-y_k$. Numerically: $(p_1-1,\ p_2,\ p_3)=(-0.3348,\ 0.2447,\ 0.0900)$; the three components sum to zero, and PyTorch finds the same values (check: `True`).

### Solution 1.2

```python hide
mlp_c = nn.Sequential(nn.Linear(784, 256), nn.ReLU(), nn.Linear(256, 128), nn.ReLU(), nn.Linear(128, 10))
cnn_c = nn.Sequential(nn.Conv2d(1, 16, 5), nn.ReLU(), nn.Conv2d(16, 32, 3), nn.ReLU(), nn.Flatten(), nn.Linear(32 * 16, 10))
NUM("c_e12_mlp", n_parameters(mlp_c)); NUM("c_e12_cnn", n_parameters(cnn_c))
```
<!--output-->
```text
NUM c_e12_mlp 235146
NUM c_e12_cnn 10186
```

(a) $784\times256+256=200{,}960$, then $256\times128+128=32{,}896$, then $128\times10+10=1{,}290$: **235,146** in total. (b) First convolution: $16\times(1\times5\times5+1)=416$; second: $32\times(16\times3\times3+1)=4{,}640$; dense layer: $(32\times4\times4)\times10+10=5{,}130$; **10,186** in total. Both counts are confirmed by `n_parameters`. Note: convolutions have very few parameters for the size of what they process; the final dense layer weighs the most.

### Solution 1.3

```python hide
xx, yy = 2.0, 1.0; ww = np.array([0.5, -1.0]); bb = np.array([0.1, 0.2]); vv = np.array([1.5, 0.5]); cc = 0.0
zc = ww * xx + bb; ac = np.maximum(zc, 0); yh = vv @ ac + cc; L = 0.5 * (yh - yy) ** 2
dy = yh - yy; dac = vv * dy; dzc = dac * (zc > 0); gw = dzc * xx
for k, v in dict(z1=zc[0], z2=zc[1], a1=ac[0], a2=ac[1], yh=yh, L=L, dy=dy, gw1=gw[0], gw2=gw[1], gb1=dzc[0], gb2=dzc[1], gv1=dy * ac[0], gv2=dy * ac[1]).items(): NUM(f"c_e13_{k}", float(v))
```
<!--output-->
```text
NUM c_e13_z1 1.1
NUM c_e13_z2 -1.8
NUM c_e13_a1 1.1
NUM c_e13_a2 0.0
NUM c_e13_yh 1.6500000000000001
NUM c_e13_L 0.21125000000000008
NUM c_e13_dy 0.6500000000000001
NUM c_e13_gw1 1.9500000000000004
NUM c_e13_gw2 0.0
NUM c_e13_gb1 0.9750000000000002
NUM c_e13_gb2 0.0
NUM c_e13_gv1 0.7150000000000002
NUM c_e13_gv2 0.0
```

Forward pass: $z=(1.10,\ -1.80)$, ReLU activations $a=(1.10,\ 0.00)$, output $\hat y=1.5\times1.10+0.5\times0=1.65$, loss $L=0.211$. Backward pass: $\partial L/\partial\hat y=\hat y-y=0.65$, which is also $\partial L/\partial c$; output gradients $\partial L/\partial v=(0.715,\ 0.000)$; for the hidden neurons, the signal is multiplied by the output weight, then by the derivative of the ReLU (1 if $z>0$, otherwise 0): $\partial L/\partial b=(0.975,\ 0.000)$ and $\partial L/\partial w=(1.950,\ 0.000)$. The gradient with respect to $w_2$ is **zero**: neuron 2 is "off" ($z_2<0$), so no signal passes through it; it will not move for this example. This is the risk of the ReLU ("dead" neurons), against which He initialization and a reasonable learning rate offer protection.

### Solution 1.4

(a) **One output, sigmoid, binary cross-entropy**: a probability for the "churns" class. (b) **Ten outputs, softmax, cross-entropy**: probabilities that sum to 1 for mutually exclusive classes. (c) **One linear output** (no activation), squared or absolute loss: a real value, not bounded. (d) **One sigmoid per topic**, binary cross-entropy for each output: the topics do not exclude one another, so no softmax.

### Solution 1.5

```python hide
aa = np.array([1.0, 2.0, 3.0, 4.0]); rr = np.random.default_rng(0)
masks = rr.random((10000, 4)) >= 0.5
outputs = masks * aa / 0.5
for k in range(4): NUM(f"c_e15_m{k}", outputs[:, k].mean())
```
<!--output-->
```text
NUM c_e15_m0 1.0048
NUM c_e15_m1 2.0408
NUM c_e15_m2 2.9682
NUM c_e15_m3 4.0048
```

(a) If we merely cut half of the values, the sum received by the next layer would be, on average, **halved** during training, but not at prediction time. Scaling by $1/(1-p)$ compensates: the **expected value** of each output is $a\cdot(1-p)\cdot\frac1{1-p}=a$. (b) The simulated mean of the output is $(1.00,\ 2.04,\ 2.97,\ 4.00)$: this is $\mathbf a$, up to simulation error. (c) At prediction time, dropout is **switched off** (`model.eval()`): all the units are active, with no further scaling, thanks to the compensation made during training.

### Solution 1.6

```python hide
def size(n, k, s=1, p=0): return (n + 2 * p - k) // s + 1
n_ = 64; steps = []
for k, s, p in [(5, 1, 0), (2, 2, 0), (3, 1, 1), (2, 2, 0), (3, 2, 0)]:
    n_ = size(n_, k, s, p); steps.append(n_)
for i, v in enumerate(steps): NUM(f"c_e16_{i}", v)
```
<!--output-->
```text
NUM c_e16_0 60
NUM c_e16_1 30
NUM c_e16_2 30
NUM c_e16_3 15
NUM c_e16_4 7
```

With $\lfloor(n+2p-k)/s\rfloor+1$: $64\to60$ ($5\times5$ conv.) $\to30$ (pooling) $\to30$ ($3\times3$ conv. with padding, the size is preserved) $\to15$ (pooling) $\to7$ ($3\times3$ conv. with stride 2).

### Solution 1.7

```python hide
r_, j_ = 1, 1; hist_r = []
for k, s in [(5, 1), (2, 2), (3, 1), (2, 2), (3, 2)]:
    r_ = r_ + (k - 1) * j_; j_ = j_ * s; hist_r.append(r_)
NUM("c_e17_final", r_); NUM("c_e17_jump", j_)
for i, v in enumerate(hist_r): NUM(f"c_e17_{i}", v)
```
<!--output-->
```text
NUM c_e17_final 20
NUM c_e17_jump 8
NUM c_e17_0 5
NUM c_e17_1 6
NUM c_e17_2 10
NUM c_e17_3 12
NUM c_e17_4 20
```

We apply the recurrence layer by layer: a field of 5 pixels after the first convolution, 6 after the first pooling, 10 after the second convolution, 12 after the second pooling, then **20** after the third convolution: a square 20 pixels on a side, on a $64\times64$ image. A neuron of the last layer therefore sees an area nearly a third as wide as the image, while each filter is only $3\times3$ or $5\times5$: this is the effect of stacking.

### Solution 1.8

```python hide
sg_ = lambda u: 1 / (1 + np.exp(-u))
xe, he, ce = -1.0, 0.0, 1.0
ie, fe, ge, oe = sg_(1 * xe + 0), sg_(0 * xe + 2), np.tanh(1 * xe + 0), sg_(0.0)
c2 = fe * ce + ie * ge; h2 = oe * np.tanh(c2)
for k, v in dict(i=ie, f=fe, g=ge, o=oe, c=c2, h=h2).items(): NUM(f"c_e18_{k}", v)
```
<!--output-->
```text
NUM c_e18_i 0.2689414213699951
NUM c_e18_f 0.8807970779778823
NUM c_e18_g -0.7615941559557649
NUM c_e18_o 0.5
NUM c_e18_c 0.6759728631680572
NUM c_e18_h 0.29444754859805194
```

Gates: input $i=\sigma(-1)=0.269$, forget $f=\sigma(2)=0.881$, output $o=\sigma(0)=0.500$; candidate $g=\tanh(-1)=-0.762$. Memory: $c_t=f\cdot1+i\cdot g=0.676$; state: $h_t=o\cdot\tanh(c_t)=0.294$. The forget gate is close to 1: most of the memory (1) is kept; the new (negative) information takes a little away from it. This is the "stable memory" behavior that makes it possible to connect distant moments.

### Solution 1.9

```python hide
s1 = np.array([10, 12, 11, 13, 15, 20, 14.0]); s2 = np.array([11, 13, 10, 14, 16, 22, 13.0])
NUM("c_e19_sn", np.mean(np.abs(s2 - s1)))
series = np.concatenate([s1, s2]); yesterday = series[6:13]
NUM("c_e19_yesterday", np.mean(np.abs(s2 - yesterday)))
```
<!--output-->
```text
NUM c_e19_sn 1.1428571428571428
NUM c_e19_yesterday 4.142857142857143
```

The seasonal naive forecast predicts week 1 for week 2: the absolute errors are $(1,1,1,1,1,2,1)$, hence an MAE of **1.14**. The "yesterday" naive forecast predicts each day by the day before; its MAE is **4.14**, much larger, because it ignores the weekly rhythm (Saturday is strong, Sunday weaker). This is why the **seasonal** naive forecast is the right baseline here.

### Solution 1.10

```python hide
w = torch.tensor(1.0, requires_grad=True); values = []
for _ in range(3):
    (3 * w).backward(); values.append(w.grad.item())
for i, v in enumerate(values): NUM(f"c_e110_{i}", v)
```
<!--output-->
```text
NUM c_e110_0 3.0
NUM c_e110_1 6.0
NUM c_e110_2 9.0
```

(a) By default, PyTorch **adds** the new gradients to those already there: without `zero_grad()`, each step uses the sum of the gradients of all the previous batches, and training can diverge or behave erratically. (b) With $L=3w$, the gradient is 3 at each calculation; but the field `w.grad` takes the values 3, 6 then 9: it **accumulates**. (This accumulation is sometimes useful, to simulate large batches, but it must be intended.)

### Solution 1.11

```python hide
from rapidfuzz.distance import Levenshtein as Lv
true_line = "INVOICE No 2025"; read_line = "INVOICF No 2O25"; no_space = "INVOICE No2025"
NUM("c_e111_n", len(true_line)); NUM("c_e111_d", Lv.distance(read_line, true_line)); NUM("c_e111_cer", Lv.distance(read_line, true_line) / len(true_line))
NUM("c_e111_d2", Lv.distance(no_space, true_line)); NUM("c_e111_cer2", Lv.distance(no_space, true_line) / len(true_line))
```
<!--output-->
```text
NUM c_e111_n 15
NUM c_e111_d 2
NUM c_e111_cer 0.13333333333333333
NUM c_e111_d2 1
NUM c_e111_cer2 0.06666666666666667
```

The true line has 15 characters. The reading contains two substitutions (E→F, 0→O): the Levenshtein distance is 2 and the CER is 2/15 = **0.133**. If only the space had been dropped, that would be a single deletion: distance 1, CER 0.067. The CER counts errors of any type, but does not say how serious they are: a `0` read as `O` in an amount is far more serious than a missing space; in practice we add business checks (is the total the sum of the lines?).

### Solution 1.12

(a) **Yes, a convolutional network**, but above all **by transfer**: with 5,000 photos, we reuse a pretrained network and train only the end of it (section 1.5). (b) **No**: logistic regression, then boosting; a network with embeddings will be just one more attempt, rarely better (section 1.6). (c) **Maybe**: with thousands of series, a global model (a single network for all the series) becomes attractive, but **after** the classical baselines (seasonal naive, boosting on lags). (d) **An existing OCR engine** (Tesseract or an equivalent service), with preprocessing and business checks; training a recognition network on 200 documents a month makes no sense.
