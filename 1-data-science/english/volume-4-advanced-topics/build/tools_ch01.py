"""Tools for chapter 1 (deep learning): loading MNIST, a minimal training loop, counting parameters.
Imported by the book's hidden blocks and by the workbook; the algorithms themselves are written out in the text."""
import os
import numpy as np
import torch
import torch.nn as nn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def set_seed(s=0):
    """Fixes every seed (numpy, torch) and limits the threads: reproducible results."""
    np.random.seed(s)
    torch.manual_seed(s)
    torch.set_num_threads(2)


def load_mnist(n_train=None, flat=False):
    """Returns (x_train, y_train, x_test, y_test) as float32 tensors in [0,1]; images (N,1,28,28), or (N,784) if flat."""
    d = np.load(os.path.join(ROOT, "data", "mnist_subset.npz"))
    xtr, ytr, xte, yte = d["x_train"], d["y_train"], d["x_test"], d["y_test"]
    if n_train:
        xtr, ytr = xtr[:n_train], ytr[:n_train]
    f = lambda x: torch.tensor(x, dtype=torch.float32).div(255).reshape(len(x), -1) if flat else torch.tensor(x, dtype=torch.float32).div(255).unsqueeze(1)
    return f(xtr), torch.tensor(ytr, dtype=torch.long), f(xte), torch.tensor(yte, dtype=torch.long)


def n_parameters(model):
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


def accuracy(model, x, y, batch=1000):
    model.eval()
    ok = 0
    with torch.no_grad():
        for i in range(0, len(x), batch):
            ok += (model(x[i:i + batch]).argmax(1) == y[i:i + batch]).sum().item()
    return ok / len(x)


def train_model(model, x, y, x_val, y_val, epochs=5, batch=128, optimizer=None, lr=1e-3, wd=0.0, batch_seed=0, patience=None):
    """Training loop (cross-entropy). Returns the history: training loss, training and validation accuracy per epoch.
    If `patience` is given, the weights of the best validation epoch are kept (early stopping)."""
    opt = optimizer(model.parameters()) if optimizer else torch.optim.Adam(model.parameters(), lr=lr, weight_decay=wd)
    g = torch.Generator().manual_seed(batch_seed)
    hist = {"loss": [], "acc_train": [], "acc_val": []}
    best, state, no_progress = -1, None, 0
    for e in range(epochs):
        model.train()
        perm = torch.randperm(len(x), generator=g)
        total = 0.0
        for i in range(0, len(x), batch):
            idx = perm[i:i + batch]
            opt.zero_grad()
            loss = nn.functional.cross_entropy(model(x[idx]), y[idx])
            loss.backward()
            opt.step()
            total += loss.item() * len(idx)
        hist["loss"].append(total / len(x))
        hist["acc_train"].append(accuracy(model, x, y))
        hist["acc_val"].append(accuracy(model, x_val, y_val))
        if patience is not None:
            if hist["acc_val"][-1] > best:
                best, no_progress = hist["acc_val"][-1], 0
                state = {k: v.clone() for k, v in model.state_dict().items()}
            else:
                no_progress += 1
                if no_progress >= patience:
                    break
    if state is not None:
        model.load_state_dict(state)
        hist["best_epoch"] = int(np.argmax(hist["acc_val"])) + 1
    return hist
