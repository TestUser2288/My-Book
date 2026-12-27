"""Downloads MNIST (OpenML "mnist_784", real handwritten digits; a public dataset, free for research and teaching) and keeps a SUBSET
(10,000 training images, 2,000 test images, stratified draw with a fixed seed) in data/mnist_subset.npz (about 2 MB).
Run it ONCE; the file is versioned. Source: LeCun, Cortes and Burges, "The MNIST database of handwritten digits"."""
import os
import numpy as np
from sklearn.datasets import fetch_openml
from sklearn.model_selection import train_test_split

d = fetch_openml("mnist_784", version=1, as_frame=False, parser="auto")
X, y = d.data.astype(np.uint8), d.target.astype(np.uint8)
Xtr, Xte, ytr, yte = train_test_split(X, y, train_size=10000, test_size=2000, stratify=y, random_state=0)
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "mnist_subset.npz")
np.savez_compressed(out, x_train=Xtr.reshape(-1, 28, 28), y_train=ytr, x_test=Xte.reshape(-1, 28, 28), y_test=yte)
print(Xtr.shape, Xte.shape, "->", out, os.path.getsize(out) // 1000, "KB")
