# Chapter 1: Deep Learning

> "A neural network is not a brain. It is a long composition of very simple functions, whose parameters we adjust by gradient descent. Everything else is engineering."

The previous volumes built models from **features that we had chosen**: the number of orders, recency, the average order value. The analyst's work was to craft the right columns, then to let a model (a regression, a forest, a boosting model) combine them. Faced with an image, a sound or a sentence, this method hits a wall: there is no "recency" column in a photograph. There are **hundreds of thousands of pixels**, and nobody can write by hand the formula that turns those pixels into "this is a 7".

**Deep learning** answers this wall with a simple idea: **learn the features too**. A network stacks layers; each one transforms the output of the previous one; the first layers learn elementary patterns (edges), the next ones assemble them (loops, corners), and the last ones decide ("it's a 7"). Everything is learned **end to end**, with the same optimization method as logistic regression: gradient descent (Volume I, section 1.3.3).

## The path through this chapter

- **1.1 Neural networks and backpropagation**: the neuron, layers, activation functions, and above all **backpropagation**, which we will compute **entirely by hand** on a small network before leaving it to the machine. Optimizers, vanishing gradients, regularization.
- **1.2 Convolutional networks**: how to exploit the structure of an image (neighborhood, repetition) with very few parameters.
- **1.3 Recurrent networks and LSTMs**: how to read a sequence (the shop's daily sales) while keeping a memory.
- ➕ **1.4 Frameworks**: PyTorch in practice, compared with TensorFlow/Keras.
- ➕ **1.5 Transfer learning, computer vision, document OCR**: reusing a network that is already trained; reading invoices.
- ➕ **1.6 Deep learning for tabular data and time series**: when it is better **not** to use it.

> 🧭 **Honesty as a guiding thread.** Deep learning is spectacular on images, sound and text, but it is neither free nor magic. Every comparison in this chapter is made **against a baseline** (logistic regression, boosting, a naive method) and with the rules of Volume III: untouched test set, several seeds, uncertainty. You will see cases where the network wins clearly, cases where it barely matches a simple method, and cases where it loses.

## The data for this chapter

| Dataset | Content | Used in |
|---|---|---|
| **MNIST** (real) | images of handwritten digits, 28 × 28 pixels; we keep 10,000 of them for training and 2,000 for testing | 1.1, 1.2, 1.5 |
| `daily_sales.csv` (simulated) | three years of the shop's daily sales | 1.3 |
| `customers_ml.csv` (simulated) | the customers of Volume III, with churn as the target | 1.6 |
| invoices (generated) | images of invoices made with a drawing library | 1.5 |

MNIST is a **real** dataset: a public database of handwritten digits (LeCun, Cortes and Burges), obtained through OpenML, free to use for research and teaching. The digits were written by hand by hundreds of people. The other datasets are simulated with fixed seeds, which lets us know the truth.

```python hide
import sys, warnings, time
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, torch, torch.nn as nn
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, "build")
import style
from style import AQUA, BLUE, INK2, MUTED, ORANGE, RED, VIOLET
from tools_ch01 import *
style.setup()


def NUM(key, value):
    """Prints a number quoted in the prose: the book's template reads it back from this output."""
    print("NUM", key, value)


set_seed(0)
xi, yi, xte, yte = load_mnist()                          # images (N, 1, 28, 28)
xt, yt, xv, yv = xi[:8000], yi[:8000], xi[8000:], yi[8000:]
NUM("n_train", len(xt) + len(xv)); NUM("n_test", len(xte))
fig, axs = plt.subplots(2, 8, figsize=(9.6, 2.9))
for k, ax in enumerate(axs.ravel()):
    ax.imshow(xt[k, 0], cmap="gray_r"); ax.set_title(str(int(yt[k])), fontsize=10, color=INK2); ax.axis("off")
style.save(fig, "ch01-digits.png")
```
<!--output-->
```text
NUM n_train 10000
NUM n_test 2000
figure: ch01-digits.png
```

![Sixteen MNIST images with their labels. Each image is an array of 28 × 28 gray levels.](figures/ch01-digits.png)

An MNIST image is nothing more than that: an array of $28\times28=784$ numbers between 0 and 255. For a model from the previous volumes, these are 784 columns with no individual meaning (pixel (14, 9) says nothing on its own). That is the whole difficulty of computer vision.
