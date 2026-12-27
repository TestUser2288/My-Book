"""Tools for chapter 7 (recommender systems): evaluation protocol and baseline models, in numpy/scipy only.

The book and the workbook import this module for the PROTOCOL (splits, metrics); the algorithms themselves (cosine, neighbors,
alternating least squares) are spelled out in the book (formulas) and in the workbook (applications).

    from tools_ch07 import *            (after sys.path.insert(0, "build"))
"""
import numpy as np
import pandas as pd
import scipy.sparse as sp

K_EVAL = 10


def load():
    """Returns (interactions, products, R); R = binary customers x products matrix (csr), rows = customer_id - 1."""
    inter = pd.read_csv("data/interactions.csv")
    prod = pd.read_csv("data/products_ml.csv")
    R = sp.csr_matrix((np.ones(len(inter)), (inter.customer_id.values - 1, inter.product_id.values - 1)), shape=(3000, 150))
    return inter, prod, R


def split(R, seed=7, min_items=5, test_share=0.25, val_share=0.20):
    """For each customer with at least `min_items` purchases, removes at random ~25% of the purchases (test), then ~20% of the rest (validation).
    Returns a dict: R_train (without test or validation), R_trainval (without test), test and val (binary matrices of the removed purchases),
    users (indices of the evaluated customers)."""
    rng = np.random.default_rng(seed)
    R = R.tocsr()
    rows_t, cols_t, rows_v, cols_v = [], [], [], []
    users = []
    for u in range(R.shape[0]):
        items = R.indices[R.indptr[u]:R.indptr[u + 1]]
        if len(items) < min_items:
            continue
        users.append(u)
        items = rng.permutation(items)
        n_t = max(1, int(round(test_share * len(items))))
        t, rest = items[:n_t], items[n_t:]
        n_v = max(1, int(round(val_share * len(rest))))
        v = rest[:n_v]
        rows_t += [u] * len(t); cols_t += list(t); rows_v += [u] * len(v); cols_v += list(v)
    shape = R.shape
    T = sp.csr_matrix((np.ones(len(cols_t)), (rows_t, cols_t)), shape=shape)
    V = sp.csr_matrix((np.ones(len(cols_v)), (rows_v, cols_v)), shape=shape)
    return {"R_train": (R - T - V).tocsr(), "R_trainval": (R - T).tocsr(), "test": T, "val": V, "users": np.array(users)}


# ------------------------------------------------------------------ models: each one returns a score matrix (customers x products)
def cosine_columns(M):
    """Cosine similarity between the columns (products) of a sparse matrix; diagonal set to zero."""
    M = M.tocsc()
    norm = np.sqrt(np.asarray(M.multiply(M).sum(axis=0)).ravel())
    norm[norm == 0] = 1
    G = (M.T @ M).toarray() / np.outer(norm, norm)
    np.fill_diagonal(G, 0)
    return G


def popularity_scores(R):
    return np.tile(np.asarray(R.sum(axis=0)).ravel(), (R.shape[0], 1)).astype(float)


def random_scores(R, seed=0):
    return np.random.default_rng(seed).random(R.shape)


def item_neighbor_scores(R, k=20, shrink=0.0):
    """Item-item: cosine similarity (with shrinkage n/(n+shrink) on the co-purchases), k nearest neighbors per product."""
    S = cosine_columns(R)
    if shrink > 0:
        co = (R.T @ R).toarray()
        S = S * co / (co + shrink)
    if k < S.shape[0]:
        threshold = -np.sort(-S, axis=1)[:, k - 1][:, None]
        S = np.where(S >= threshold, S, 0.0)
    return np.asarray(R @ S)


def user_neighbor_scores(R, k=50):
    """User-user: cosine between customers, k nearest neighbors; score = sum of the similarities of the neighbors who bought."""
    R = R.tocsr()
    norm = np.sqrt(np.asarray(R.multiply(R).sum(axis=1)).ravel()); norm[norm == 0] = 1
    G = (R @ R.T).toarray() / np.outer(norm, norm)
    np.fill_diagonal(G, 0)
    threshold = -np.sort(-G, axis=1)[:, k - 1][:, None]
    G = np.where(G >= threshold, G, 0.0)
    return np.asarray(G @ R.toarray())


def content_scores(R, prod):
    """Content: customer profile = mean of the features (category dummies, standardized log price) of the purchases; cosine."""
    F = pd.get_dummies(prod["category"], dtype=float).to_numpy()
    lp = np.log(prod["price"].to_numpy()); F = np.hstack([F, ((lp - lp.mean()) / lp.std())[:, None]])
    n = np.asarray(R.sum(axis=1)).ravel(); n[n == 0] = 1
    P = (R @ F) / n[:, None]
    nP = np.linalg.norm(P, axis=1, keepdims=True); nP[nP == 0] = 1
    nF = np.linalg.norm(F, axis=1, keepdims=True)
    return (P / nP) @ (F / nF).T


def implicit_als(R, k=10, lam=5.0, alpha=10.0, n_iter=12, seed=0):
    """Alternating least squares for implicit feedback (confidence c = 1 + alpha * r). Returns the factors (U, V)."""
    rng = np.random.default_rng(seed)
    R = R.tocsr(); Rt = R.T.tocsr()
    n, m = R.shape
    U = 0.1 * rng.standard_normal((n, k)); V = 0.1 * rng.standard_normal((m, k))

    def step(A, F_fixed):
        FtF = F_fixed.T @ F_fixed + lam * np.eye(k)
        out = np.zeros((A.shape[0], k))
        for i in range(A.shape[0]):
            idx = A.indices[A.indptr[i]:A.indptr[i + 1]]
            if len(idx) == 0:
                continue
            Fi = F_fixed[idx]
            M = FtF + alpha * Fi.T @ Fi            # V'V + V'(C_u - I)V + lam I   with c - 1 = alpha on the purchases
            b = (1 + alpha) * Fi.sum(axis=0)        # V' C_u p_u: confidence 1 + alpha on the purchases
            out[i] = np.linalg.solve(M, b)
        return out

    for _ in range(n_iter):
        U = step(R, V)
        V = step(Rt, U)
    return U, V


def als_scores(R, **kw):
    U, V = implicit_als(R, **kw)
    return U @ V.T


def svd_scores(R, k=10, seed=0):
    from sklearn.decomposition import TruncatedSVD
    svd = TruncatedSVD(n_components=k, random_state=seed)
    Z = svd.fit_transform(R)
    return Z @ svd.components_


# ------------------------------------------------------------------ metrics
def evaluate(S, R_known, target, users, k=K_EVAL):
    """Evaluates a ranking. S: scores (customers x products); R_known: purchases already known (excluded from the ranking);
    target: binary matrix of the removed purchases. Returns one row per customer: precision, recall, ap, ndcg, hit (>= 1 hit)."""
    S = np.array(S, dtype=float)[users]
    known = R_known.toarray()[users] > 0
    S[known] = -np.inf
    rel = target.toarray()[users] > 0
    # rank of the products by decreasing score (ties broken by index: deterministic)
    order = np.argsort(-S, axis=1, kind="stable")[:, :k]
    hits = np.take_along_axis(rel, order, axis=1)
    n_rel = rel.sum(axis=1)
    precision = hits.sum(axis=1) / k
    recall = hits.sum(axis=1) / n_rel
    cumulative = np.cumsum(hits, axis=1)
    ranks = np.arange(1, k + 1)
    ap = (hits * cumulative / ranks).sum(axis=1) / np.minimum(n_rel, k)
    gain = 1 / np.log2(ranks + 1)
    dcg = (hits * gain).sum(axis=1)
    idcg = np.array([gain[:min(int(n), k)].sum() for n in n_rel])
    return pd.DataFrame({"precision": precision, "recall": recall, "ap": ap, "ndcg": dcg / idcg, "hit": (hits.sum(axis=1) > 0).astype(float),
                         "recommended": list(order)}, index=users)


def summary(df):
    return df[["precision", "recall", "ap", "ndcg", "hit"]].mean()


def bootstrap_ci(values, B=2000, seed=0):
    """95% confidence interval for the mean, by bootstrap over the customers."""
    rng = np.random.default_rng(seed)
    v = np.asarray(values, float)
    m = rng.choice(v, (B, len(v))).mean(axis=1)
    return np.percentile(m, [2.5, 97.5])


# ------------------------------------------------------------------ cold start for a customer: "fold-in"
def customer_vector(V, items, lam=50.0, alpha=8.0):
    """Factor of a customer from the list of purchases, with the product factors V held fixed (one ALS step)."""
    k = V.shape[1]
    if len(items) == 0:
        return np.zeros(k)
    Vi = V[items]
    return np.linalg.solve(V.T @ V + lam * np.eye(k) + alpha * Vi.T @ Vi, (1 + alpha) * Vi.sum(axis=0))


# ------------------------------------------------------------------ simulation: a changing world (random split vs time split)
def drifting_world(n_users=2000, n_items=100, k=4, seed=11, n_moving=30):
    """Two periods; between them, the popularity of `n_moving` products changes (some rise, others fall). Returns (R1, R2)."""
    rng = np.random.default_rng(seed)
    U = rng.standard_normal((n_users, k)); V = rng.standard_normal((n_items, k))
    pop1 = rng.normal(0, 0.8, n_items)
    pop2 = pop1.copy()
    moving = rng.choice(n_items, n_moving, replace=False)
    pop2[moving] += rng.choice([-1.8, 1.8], n_moving)
    aff = 0.55 * U @ V.T
    p1 = 1 / (1 + np.exp(-(-3.4 + pop1[None, :] + aff)))
    p2 = 1 / (1 + np.exp(-(-3.4 + pop2[None, :] + aff)))
    R1 = sp.csr_matrix((rng.random((n_users, n_items)) < p1).astype(float))
    R2 = sp.csr_matrix((rng.random((n_users, n_items)) < p2).astype(float))
    return R1, R2


# ------------------------------------------------------------------ simulation: feedback loop (exposure -> purchases -> model -> exposure)
def feedback_loop(epsilon, rate=False, n_rounds=40, n_users=1500, n_items=60, k=4, display=5, seed=5):
    """In each round, every customer sees `display` products (the most popular ones according to the observed purchases, except for a share epsilon drawn at random)
    and buys a displayed product with a probability that depends on their real taste; they also buy, rarely, outside the display.
    Returns one row per round: share of the purchases concentrated on 5 products, number of products bought, correlation between observed purchases and real appeal, number of the 5 truly best products present in the display."""
    rng = np.random.default_rng(seed)
    U = rng.standard_normal((n_users, k)); V = rng.standard_normal((n_items, k))
    appeal = rng.normal(0, 0.7, n_items)
    p = 1 / (1 + np.exp(-(-1.5 + appeal[None, :] + 0.6 * U @ V.T)))            # real taste: probability of buying if displayed
    obs = np.ones(n_items)                                                       # observed purchases (uniform start)
    expo = np.zeros(n_items)                                                     # number of times displayed
    rows = []
    for t in range(n_rounds):
        key = (obs + 1) / (expo + 10) if rate else obs                          # smoothed purchase rate, or plain number of purchases
        ranking = np.argsort(-key, kind="stable")
        seen = np.tile(ranking[:display], (n_users, 1))
        rand = rng.random((n_users, display)) < epsilon                          # part of the display is exploratory
        seen = np.where(rand, rng.integers(0, n_items, (n_users, display)), seen)
        display_purchase = rng.random((n_users, display)) < np.take_along_axis(p, seen, axis=1)
        expo = expo + np.bincount(seen.ravel(), minlength=n_items)
        new = np.bincount(seen[display_purchase], minlength=n_items).astype(float)
        outside = rng.random((n_users, n_items)) < 0.004 * p                      # spontaneous purchases, outside the display
        new += outside.sum(axis=0)
        obs = obs + new
        share = np.sort(obs)[::-1][:5].sum() / obs.sum()
        rho = pd.Series(obs).corr(pd.Series(p.mean(axis=0)), method="spearman")
        best = set(np.argsort(-p.mean(axis=0))[:5])
        rows.append({"round": t + 1, "top5_share": share, "products_bought": int((new > 0).sum()), "true_correlation": rho,
                     "best_displayed": len(best & set(np.argsort(-((obs + 1) / (expo + 10) if rate else obs), kind="stable")[:5]))})
    return pd.DataFrame(rows)
