"""Tools for chapter 8 (semi-supervised and active learning): prepared datasets, acquisition strategies,
active learning loop. Used by the hidden blocks of the book; the workbook rewrites the essential parts by hand.

    import sys; sys.path.insert(0, "build"); import tools_ch08 as o
"""
import warnings

import numpy as np
import pandas as pd
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")


# ------------------------------------------------------------------ data
def load_digits_split(seed=0):
    """Handwritten digits (REAL scikit-learn dataset): training pool (1,347 images) and test set (450)."""
    d = load_digits()
    X, y = d.data / 16.0, d.target
    return train_test_split(X, y, test_size=0.25, random_state=seed, stratify=y)


def load_churn(path="data/customers_ml.csv", seed=0):
    """Customers of the shop: pool (9,000) and test (3,000), standardized features, without the leaky column."""
    c = pd.read_csv(path)
    X = c.drop(columns=["customer_id", "churn_90d", "spend_6m", "true_segment", "orders_after_target"])
    X = pd.get_dummies(X, columns=["city", "acquisition_channel", "device", "preferred_category"], dummy_na=True, dtype=float)
    X = X.fillna(X.median())
    Xp, Xt, yp, yt = train_test_split(X.to_numpy(), c["churn_90d"].to_numpy(), test_size=0.25, random_state=seed, stratify=c["churn_90d"])
    sc = StandardScaler().fit(Xp)
    return sc.transform(Xp), sc.transform(Xt), yp, yt


def draw_labels(y, n, rng, stratified=False, min_positives=2):
    """Indices of the n "labeled" examples. If stratified: class proportions are respected (at least `min_positives` positives)."""
    if not stratified:
        return rng.choice(len(y), n, replace=False)
    pos = np.where(y == 1)[0]
    k = max(min_positives, int(round(n * y.mean())))
    return np.r_[rng.choice(pos, k, replace=False), rng.choice(np.where(y == 0)[0], n - k, replace=False)]


# ------------------------------------------------------------------ acquisition scores (higher = more useful to label)
def full_proba(model, X, k):
    """predict_proba with all k classes (classes never seen get probability 0)."""
    P = np.zeros((len(X), k))
    P[:, model.classes_] = model.predict_proba(X)
    return P


def uncertainty_score(P):
    return 1 - P.max(axis=1)


def margin_score(P):
    s = np.sort(P, axis=1)
    return 1 - (s[:, -1] - s[:, -2])


def entropy_score(P):
    return -(P * np.log(P + 1e-12)).sum(axis=1)


def committee_score(models, X, k):
    """Entropy of the vote of a committee of models ("query by committee")."""
    votes = np.stack([m.predict(X) for m in models])             # (n_models, n)
    freq = np.stack([(votes == c).mean(axis=0) for c in range(k)], axis=1)
    return -(freq * np.log(freq + 1e-12)).sum(axis=1)


def density(X, n_ref=400, seed=0):
    """Mean cosine similarity of each point to a reference sample: high = "typical" point of the pool."""
    rng = np.random.default_rng(seed)
    ref = X[rng.choice(len(X), min(n_ref, len(X)), replace=False)]
    A = X / (np.linalg.norm(X, axis=1, keepdims=True) + 1e-12)
    B = ref / (np.linalg.norm(ref, axis=1, keepdims=True) + 1e-12)
    return (A @ B.T).mean(axis=1)


def init_medoids(X, k, seed=0):
    """Cold start: have the k "medoids" labeled (the point closest to the center of each k-means cluster)."""
    from sklearn.cluster import KMeans
    centers = KMeans(k, n_init=5, random_state=seed).fit(X).cluster_centers_
    return np.array([int(np.argmin(((X - c) ** 2).sum(axis=1))) for c in centers])


# ------------------------------------------------------------------ the active learning loop
def active_loop(Xp, yp, Xt, yt, strategy, idx0, batch, budget, seed, k, metric="acc", beta=1.0, n_committee=5, return_labeled=False):
    """Pool-based loop: train, score the unlabeled points, request `batch` labels, start again.
    Returns an array (n_labels, test_score, share_of_labeled_positives, mean_test_probability)."""
    rng = np.random.default_rng(seed)
    labeled = list(idx0)
    dens = density(Xp, seed=seed) if strategy == "density" else None
    rows = []
    while True:
        m = LogisticRegression(max_iter=1000).fit(Xp[labeled], yp[labeled])
        if metric == "acc":
            s = m.score(Xt, yt); ptest = np.nan
        else:
            Pt = m.predict_proba(Xt)[:, 1]; s = roc_auc_score(yt, Pt); ptest = Pt.mean()
        rows.append((len(labeled), s, yp[labeled].mean(), ptest))
        if len(labeled) >= budget:
            break
        free = np.setdiff1d(np.arange(len(Xp)), labeled)
        if strategy == "random":
            chosen = rng.choice(free, batch, replace=False)
        else:
            P = full_proba(m, Xp[free], k)
            if strategy == "uncertainty":
                sc = uncertainty_score(P)
            elif strategy == "margin":
                sc = margin_score(P)
            elif strategy == "entropy":
                sc = entropy_score(P)
            elif strategy == "density":
                sc = entropy_score(P) * dens[free] ** beta
            elif strategy == "committee":
                members = []
                for _ in range(n_committee):
                    b = rng.choice(labeled, len(labeled), replace=True)
                    members.append(LogisticRegression(max_iter=1000).fit(Xp[b], yp[b]))
                sc = committee_score(members, Xp[free], k)
            else:
                raise ValueError(strategy)
            sc = sc + 1e-9 * rng.random(len(sc))                  # breaks ties in a reproducible way
            chosen = free[np.argsort(-sc)[:batch]]
        labeled.extend(int(i) for i in chosen)
    return (np.array(rows), np.array(labeled)) if return_labeled else np.array(rows)


# ------------------------------------------------------------------ semi-supervised comparisons
def semi_curve(Xp, yp, Xt, yt, budgets, seeds, threshold=0.9, k=7, alpha=0.2, base=100):
    """Accuracy on the test set by number of labels: supervised model alone, self-training, label spreading.
    Returns a dict name -> array (n_budgets, n_seeds). The labels are drawn at random (seed base+s)."""
    from sklearn.semi_supervised import LabelSpreading, SelfTrainingClassifier
    out = {"supervised": [], "self_training": [], "spreading": []}
    for nl in budgets:
        rows = {"supervised": [], "self_training": [], "spreading": []}
        for s in range(seeds):
            rng = np.random.default_rng(base + s)
            idx = rng.choice(len(Xp), nl, replace=False)
            y_part = np.full(len(Xp), -1)
            y_part[idx] = yp[idx]
            rows["supervised"].append(LogisticRegression(max_iter=2000).fit(Xp[idx], yp[idx]).score(Xt, yt))
            rows["self_training"].append(SelfTrainingClassifier(LogisticRegression(max_iter=2000), threshold=threshold).fit(Xp, y_part).score(Xt, yt))
            rows["spreading"].append(LabelSpreading(kernel="knn", n_neighbors=k, alpha=alpha, max_iter=200).fit(Xp, y_part).score(Xt, yt))
        for name in out:
            out[name].append(rows[name])
    return {name: np.array(v) for name, v in out.items()}
