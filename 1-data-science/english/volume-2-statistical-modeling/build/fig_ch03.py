"""Figures for chapter 3 (Multivariate Analysis) of Volume II.
Usage: python3 build/fig_ch03.py [function_name ...]   (no argument: all the figures)"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import style  # noqa: E402
from style import AQUA, BLUE, INK2, MUTED, ORANGE, RED, VIOLET  # noqa: E402

import matplotlib.pyplot as plt  # noqa: E402

style.setup()
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def survey():
    q = pd.read_csv(os.path.join(ROOT, "data", "satisfaction_survey.csv"))
    return q, q[[f"q{j}" for j in range(1, 9)]]


def pca_cov(M):
    w, V = np.linalg.eigh(np.cov(M, rowvar=False))
    o = np.argsort(w)[::-1]
    w, V = w[o], V[:, o]
    V = V * np.sign(V[np.abs(V).argmax(axis=0), np.arange(V.shape[1])])
    return w, V


def survey_correlations():
    q, Q = survey()
    R = Q.corr().to_numpy()
    fig, ax = plt.subplots(figsize=(5.4, 4.6))
    im = ax.imshow(R, cmap=style.DIV, vmin=-1, vmax=1)
    ax.set_xticks(range(8)); ax.set_yticks(range(8))
    ax.set_xticklabels(Q.columns); ax.set_yticklabels(Q.columns)
    ax.grid(False)
    for i in range(8):
        for j in range(8):
            ax.text(j, i, f"{R[i, j]:.2f}".replace("0.", ".") if i != j else "1", ha="center", va="center",
                    fontsize=8, color="white" if abs(R[i, j]) > 0.6 else style.INK)
    ax.axhline(3.5, color="white", lw=2); ax.axvline(3.5, color="white", lw=2)
    ax.set_title("Correlations between the eight questions", pad=24)
    ax.text(1.5, -0.75, "products", ha="center", color=BLUE, fontsize=9)
    ax.text(5.5, -0.75, "service", ha="center", color=ORANGE, fontsize=9)
    fig.colorbar(im, ax=ax, shrink=0.8, label="correlation")
    style.save(fig, "ch03-survey-correlations.png")


def pca_2d():
    X = np.array([[4, 4], [5, 3], [6, 6], [7, 5], [8, 7]], float)
    m = X.mean(0)
    Xc = X - m
    w, V = np.linalg.eigh(np.cov(Xc, rowvar=False))
    o = np.argsort(w)[::-1]; w, V = w[o], V[:, o]
    V = V * np.sign(V[0])                       # axis 1 points to the right
    fig, ax = plt.subplots(figsize=(6.2, 4.8))
    t = np.linspace(-3.4, 3.4, 2)
    ax.plot(m[0] + t * V[0, 0], m[1] + t * V[1, 0], color=BLUE, lw=2, zorder=2)
    ax.plot(m[0] + t * V[0, 1], m[1] + t * V[1, 1], color=VIOLET, lw=1.4, ls="--", zorder=2)
    proj = (Xc @ V[:, [0]]) @ V[:, [0]].T + m
    for (x, y), (px, py) in zip(X, proj):
        ax.plot([x, px], [y, py], color=MUTED, lw=1, zorder=1)
    ax.scatter(*proj.T, color=BLUE, s=22, zorder=3, facecolor="white", linewidth=1.5)
    ax.scatter(*X.T, color=ORANGE, s=48, zorder=4)
    for lab, (x, y) in zip("ABCDE", X):
        ax.annotate(lab, (x, y), textcoords="offset points", xytext=(-9, 5), color=INK2, fontsize=10)
    ax.scatter(*m, marker="+", color=style.INK, s=90, zorder=5)
    ax.annotate("axis 1: 90% of the variance", (m[0] - 2.2 * V[0, 0], m[1] - 2.2 * V[1, 0]), xytext=(6, -44),
                textcoords="offset points", color=BLUE, fontsize=9)
    ax.annotate("axis 2: 10%", (m[0] + 1.9 * V[0, 1], m[1] + 1.9 * V[1, 1]), xytext=(6, 4),
                textcoords="offset points", color=VIOLET, fontsize=9)
    ax.set_xlabel("number of orders in the year")
    ax.set_ylabel("average order value (tens of $)")
    ax.set_xlim(2.8, 9.2); ax.set_ylim(1.8, 8.6); ax.set_aspect("equal")
    ax.set_title("Five customers and their principal axes")
    style.save(fig, "ch03-pca-2d.png")


def pca_scree_biplot():
    q, Q = survey()
    Z = ((Q - Q.mean()) / Q.std()).to_numpy()
    w, V = pca_cov(Z)
    n, p = Z.shape
    rng = np.random.default_rng(3)
    sim = np.array([np.sort(np.linalg.eigvalsh(np.corrcoef(rng.normal(size=(n, p)), rowvar=False)))[::-1] for _ in range(500)])
    threshold = np.percentile(sim, 95, axis=0)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.6), gridspec_kw={"width_ratios": [1, 1.15]})
    k = np.arange(1, 9)
    a1.plot(k, w, "o-", color=BLUE)
    a1.plot(k, threshold, "o--", color=MUTED, ms=4, lw=1.4)
    a1.axhline(1, color=RED, lw=1, ls=":")
    a1.text(8.1, 1.04, "Kaiser (1)", color=RED, fontsize=8, ha="right", va="bottom")
    a1.text(7.9, threshold[-1] - 0.06, "parallel analysis threshold", color=MUTED, fontsize=8, ha="right", va="top")
    a1.text(2.15, w[1] + 0.08, f"{w[1]:.2f}", color=BLUE, fontsize=8)
    a1.text(1.15, w[0] + 0.02, f"{w[0]:.2f}", color=BLUE, fontsize=8)
    a1.set_xlabel("component number"); a1.set_ylabel("eigenvalue")
    a1.set_title("Scree plot: two components dominate")
    a1.set_ylim(0, 3.2)
    T = Z @ V[:, :2]
    sample = np.random.default_rng(5).choice(n, 300, replace=False)
    a2.scatter(T[sample, 0], T[sample, 1], s=9, color=MUTED, alpha=0.5, edgecolor="none")
    ld = V[:, :2] * np.sqrt(w[:2])
    scale = 3.2
    for j, name in enumerate(Q.columns):
        col = BLUE if j < 4 else ORANGE
        a2.annotate("", xy=(ld[j, 0] * scale, ld[j, 1] * scale), xytext=(0, 0),
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=1.4))
    for group, col, dy in [(slice(0, 4), BLUE, 0.55), (slice(4, 8), ORANGE, -0.55)]:
        tip = ld[group].mean(0) * scale
        a2.text(tip[0] + 0.25, tip[1] + dy, "q1 to q4" if col == BLUE else "q5 to q8", color=col, fontsize=10,
                ha="left", va="center", fontweight="bold")
    a2.axhline(0, color=style.AXIS, lw=0.8); a2.axvline(0, color=style.AXIS, lw=0.8)
    a2.set_xlabel(f"PC1 ({w[0] / w.sum():.0%} of the variance)")
    a2.set_ylabel(f"PC2 ({w[1] / w.sum():.0%})")
    a2.set_title("PC1-PC2 plane: products (blue) and service (orange)")
    a2.set_xlim(-4.6, 4.6); a2.set_ylim(-4.6, 4.6)
    plt.tight_layout()
    style.save(fig, "ch03-pca-scree-biplot.png")


def varimax(L, gamma=1.0, iterations=100, tol=1e-9):
    p, k = L.shape
    T = np.eye(k); crit = 0.0
    for _ in range(iterations):
        Lr = L @ T
        u, s, vt = np.linalg.svd(L.T @ (Lr**3 - (gamma / p) * Lr @ np.diag((Lr**2).sum(axis=0))))
        T = u @ vt
        if s.sum() < crit * (1 + tol):
            break
        crit = s.sum()
    return L @ T, T


def fa_rotation():
    from sklearn.decomposition import FactorAnalysis
    q, Q = survey()
    Z = ((Q - Q.mean()) / Q.std()).to_numpy()
    L = FactorAnalysis(2, rotation=None, random_state=0).fit(Z).components_.T
    L = L * np.sign(L.sum(axis=0))            # sign: the loadings of each column have a positive sum
    Lr, T = varimax(L)
    # signs: the largest loading of each column is positive
    Lr = Lr * np.sign(Lr[np.abs(Lr).argmax(axis=0), [0, 1]])
    # column 1 = products if possible (for a stable figure)
    if np.abs(Lr[:4, 0]).mean() < np.abs(Lr[:4, 1]).mean():
        Lr = Lr[:, ::-1]
        T = T[:, ::-1]
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.9))
    for ax, M, title, off in [(axes[0], L, "Before rotation", (-105, 6)), (axes[1], Lr, "After varimax rotation", (10, 12))]:
        for j in range(8):
            col = BLUE if j < 4 else ORANGE
            ax.scatter(M[j, 0], M[j, 1], color=col, s=40, zorder=3)
        # group labels rather than eight overlapping labels
        for g, col, name in [(slice(0, 4), BLUE, "q1 to q4"), (slice(4, 8), ORANGE, "q5 to q8")]:
            cx, cy = M[g].mean(0)
            ax.annotate(name, (cx, cy), xytext=off if col == BLUE else (10, -16), textcoords="offset points",
                        color=col, fontsize=10, fontweight="bold")
        ax.axhline(0, color=style.AXIS, lw=0.8); ax.axvline(0, color=style.AXIS, lw=0.8)
        ax.set_xlim(-1, 1); ax.set_ylim(-1, 1); ax.set_box_aspect(1)
        ax.set_title(title)
    axes[0].set_xlabel("factor 1 (raw)"); axes[0].set_ylabel("factor 2 (raw)")
    axes[1].set_xlabel("factor 1 (products)"); axes[1].set_ylabel("factor 2 (service)")
    # rotated axes drawn on the left-hand figure
    for j, (dx, dy) in enumerate(T.T):
        axes[0].plot([-dx * 0.9, dx * 0.9], [-dy * 0.9, dy * 0.9], color=MUTED, lw=1.2, ls="--")
    axes[0].text(0.0, -0.93, "dashes: the axes after rotation", color=MUTED, fontsize=8, ha="center")
    plt.tight_layout()
    style.save(fig, "ch03-fa-rotation.png")


# ---------- section 3.3: clustering ----------
def kmeans(X, k, rng, n_init=10, max_iter=100):
    best = None
    for _ in range(n_init):
        centers = [X[rng.integers(len(X))]]
        for _ in range(k - 1):
            d2 = ((X[:, None, :] - np.array(centers)[None, :, :]) ** 2).sum(axis=2).min(axis=1)
            centers.append(X[rng.choice(len(X), p=d2 / d2.sum())])
        centers = np.array(centers)
        steps = [centers.copy()]
        for iteration in range(max_iter):
            d = ((X[:, None, :] - centers[None, :, :]) ** 2).sum(axis=2)
            labels = d.argmin(axis=1)
            new = np.array([X[labels == j].mean(axis=0) if (labels == j).any() else centers[j] for j in range(k)])
            if np.allclose(new, centers):
                break
            centers = new
            steps.append(centers.copy())
        W = ((X - centers[labels]) ** 2).sum()
        if best is None or W < best["W"]:
            best = {"W": W, "labels": labels, "centers": centers, "iterations": iteration + 1, "steps": steps}
    return best


def simulated_data():
    rng = np.random.default_rng(11)
    profiles = {"occasional": (300, (1.5, 35), (0.7, 8)),
                "loyal": (200, (6.0, 50), (1.4, 10)),
                "gifts": (100, (3.0, 110), (0.9, 15))}
    chunks, truth = [], []
    for number, (name, (n_p, means, sds)) in enumerate(profiles.items()):
        chunks.append(rng.normal(means, sds, size=(n_p, 2)))
        truth += [number] * n_p
    sim = np.vstack(chunks)
    sim[:, 0] = np.clip(sim[:, 0], 0, None)
    return sim, np.array(truth), (sim - sim.mean(axis=0)) / sim.std(axis=0)


def customer_data():
    c = pd.read_csv(os.path.join(ROOT, "data", "customers.csv"))
    act = c[c["orders_per_year"] > 0].copy()
    var = ["orders_per_year", "average_order", "tenure_months", "age"]
    return act, ((act[var] - act[var].mean()) / act[var].std()).to_numpy()


def kmeans_iterations():
    sim, truth, Zs = simulated_data()
    r = kmeans(Zs, 3, np.random.default_rng(0), n_init=1)
    steps = r["steps"] + [r["centers"]]
    chosen = [0, 1, 2, len(steps) - 1] if len(steps) > 3 else list(range(len(steps)))
    chosen = sorted(set(chosen))
    titles = {0: "initialization (k-means++)"}
    fig, axes = plt.subplots(1, len(chosen), figsize=(3.3 * len(chosen), 3.6), sharex=True, sharey=True)
    for ax, e in zip(axes, chosen):
        centers = steps[e]
        lab = ((Zs[:, None, :] - centers[None]) ** 2).sum(axis=2).argmin(axis=1)
        for j, col in enumerate([BLUE, ORANGE, AQUA]):
            ax.scatter(*Zs[lab == j].T, s=6, color=col, alpha=0.55, edgecolor="none")
            ax.scatter(*centers[j], marker="D", s=70, color=col, edgecolor=style.INK, linewidth=1.2, zorder=5)
        ax.set_title(titles.get(e, "final solution" if e == chosen[-1] else f"step {e}"), fontsize=10)
        ax.set_xlabel("orders per year (standardized)")
    axes[0].set_ylabel("average order value (standardized)")
    plt.tight_layout()
    style.save(fig, "ch03-kmeans-iterations.png")


def choosing_k():
    from sklearn.metrics import silhouette_score
    sim, truth, Zs = simulated_data()
    act, Zc = customer_data()
    res = {}
    for name, Z, kmax in [("sim", Zs, 7), ("customers", Zc, 8)]:
        W, S = [], []
        for k in range(1, kmax + 1):
            r = kmeans(Z, k, np.random.default_rng(0), n_init=10 if name == "sim" else 5)  # as in the tables of 3.3
            W.append(r["W"])
            S.append(silhouette_score(Z, r["labels"]) if k > 1 else np.nan)
        res[name] = (np.array(W), np.array(S))
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.2))
    for name, col, lab in [("sim", BLUE, "simulated customers\n(3 true profiles)"), ("customers", ORANGE, "real customers")]:
        W, S = res[name]
        k = np.arange(1, len(W) + 1)
        a1.plot(k, W / W[0], "o-", color=col, ms=4)
        a2.plot(k[1:], S[1:], "o-", color=col, ms=4)
        a1.text(k[-1] + 0.12, (W / W[0])[-1], lab, color=col, fontsize=9, va="center")
        a2.text(k[-1] + 0.12, S[-1], lab, color=col, fontsize=9, va="center")
    a1.set_xlim(0.7, 10.2); a2.set_xlim(1.7, 10.2)
    a1.set_xlabel("number of clusters k"); a1.set_ylabel("within-cluster variance W(k) / W(1)")
    a1.set_title("The elbow: sharp only if the clusters exist")
    a2.set_xlabel("number of clusters k"); a2.set_ylabel("average silhouette")
    a2.set_title("The silhouette: a clear maximum at the right k")
    a2.set_ylim(0, 0.8)
    plt.tight_layout()
    style.save(fig, "ch03-choosing-k.png")


def dendrogram_figure():
    from scipy.cluster.hierarchy import dendrogram, linkage, set_link_color_palette
    sim, truth, Zs = simulated_data()
    idx = np.random.default_rng(2).choice(len(Zs), 40, replace=False)
    L = linkage(Zs[idx], method="ward")
    threshold = (L[-3, 2] + L[-2, 2]) / 2
    set_link_color_palette([BLUE, ORANGE, AQUA])
    fig, ax = plt.subplots(figsize=(10, 4.2))
    dendrogram(L, color_threshold=threshold, above_threshold_color=MUTED, no_labels=True, ax=ax)
    ax.axhline(threshold, color=RED, ls="--", lw=1.2)
    ax.text(0.5, threshold + 0.4, "cut: 3 clusters", color=RED, fontsize=9)
    ax.set_ylabel("merge height (Ward's criterion)")
    ax.set_xlabel("40 customers drawn at random")
    ax.grid(False)
    ax.set_title("Dendrogram: two big jumps, hence three clusters")
    style.save(fig, "ch03-dendrogram.png")
    set_link_color_palette(None)


def moons():
    from sklearn.cluster import AgglomerativeClustering, KMeans
    from sklearn.datasets import make_moons
    X, y = make_moons(n_samples=300, noise=0.07, random_state=0)
    km = KMeans(2, n_init=10, random_state=0).fit_predict(X)
    sg = AgglomerativeClustering(2, linkage="single").fit_predict(X)
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), sharey=True)
    for ax, lab, title in [(axes[0], km, "k-means: cuts each crescent"), (axes[1], sg, "hierarchical, single linkage: follows the shape")]:
        for j, col in enumerate([BLUE, ORANGE]):
            ax.scatter(*X[lab == j].T, s=12, color=col, alpha=0.8, edgecolor="none")
        ax.set_title(title, fontsize=10); ax.set_aspect("equal")
    plt.tight_layout()
    style.save(fig, "ch03-moons.png")


def customer_segments():
    act, Zc = customer_data()
    r = kmeans(Zc, 4, np.random.default_rng(0), n_init=10)
    w, V = np.linalg.eigh(np.cov(Zc, rowvar=False))
    V = V[:, np.argsort(w)[::-1]]
    T = Zc @ V[:, :2]
    fig, ax = plt.subplots(figsize=(7, 5))
    for j, col in enumerate([BLUE, ORANGE, AQUA, VIOLET]):
        ax.scatter(*T[r["labels"] == j].T, s=7, color=col, alpha=0.55, edgecolor="none")
        cx, cy = T[r["labels"] == j].mean(axis=0)
        ax.text(cx, cy, str(j), color="white", fontsize=11, fontweight="bold", ha="center", va="center",
                bbox=dict(boxstyle="circle,pad=0.3", fc=col, ec="white"))     # same segment numbers as in the text
    ax.set_xlabel("principal component 1"); ax.set_ylabel("principal component 2")
    ax.set_title("Four segments drawn in a continuous cloud")
    style.save(fig, "ch03-customer-segments.png")


# ---------- section 3.4: correspondence analysis ----------
def correspondence_analysis(N):
    N = np.asarray(N, dtype=float)
    P = N / N.sum()
    r, c = P.sum(axis=1), P.sum(axis=0)
    S = (P - np.outer(r, c)) / np.sqrt(np.outer(r, c))
    U, sv, Vt = np.linalg.svd(S, full_matrices=False)
    return {"inertia": sv**2, "F": (U / np.sqrt(r)[:, None]) * sv, "G": (Vt.T / np.sqrt(c)[:, None]) * sv}


def active_customers():
    c = pd.read_csv(os.path.join(ROOT, "data", "customers.csv"))
    a = c[c["orders_per_year"] > 0].copy()
    a["order_tier"] = pd.qcut(a["average_order"], 4, labels=["T1 very small", "T2 small", "T3 large", "T4 very large"])
    a["age_group"] = pd.cut(a["age"], [0, 29, 39, 200], labels=["under 30", "30-39", "40 and over"])
    return a


def ca_map():
    a = active_customers()
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.3))
    for ax, (r, cn), title, lim in [(axes[0], ("acquisition_channel", "order_tier"), "channel x order value: a strong association", 0.62),
                                    (axes[1], ("acquisition_channel", "city"), "channel x city: no association", 0.14)]:
        N = pd.crosstab(a[r], a[cn])
        ca = correspondence_analysis(N.values)
        box = dict(boxstyle="round,pad=0.12", fc=style.SURFACE, ec="none", alpha=0.85)
        pts = [(name, x, y, BLUE, "o") for name, (x, y) in zip(N.index, ca["F"][:, :2])]
        pts += [(str(name), x, y, ORANGE, "s") for name, (x, y) in zip(N.columns, ca["G"][:, :2])]
        for name, x, y, col, marker in pts:
            ax.scatter(x, y, color=col, s=60, marker=marker, zorder=3)
        # labels: alternate above / below, following the order of the x-coordinates
        for rank, (name, x, y, col, marker) in enumerate(sorted(pts, key=lambda t: t[1])):
            dy = 11 if rank % 2 == 0 else -17
            shift = ({"Shop": (0, 12), "Another city": (-44, -4), "City B": (4, 12), "City C": (22, 9), "Website": (26, -15)} if cn == "city"
                     else {"T2 small": (-24, 11), "Website": (12, 12), "T3 large": (10, -18)})
            ax.annotate(name, (x, y), xytext=shift.get(name, (0, dy)), textcoords="offset points", ha="center", color=col,
                        fontsize=9, fontweight="bold" if marker == "o" else "normal", bbox=box, zorder=4)
        ax.axhline(0, color=style.AXIS, lw=0.8); ax.axvline(0, color=style.AXIS, lw=0.8)
        share = 100 * ca["inertia"] / ca["inertia"].sum()
        ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_box_aspect(1)
        ax.set_xlabel(f"axis 1 ({share[0]:.0f}% of the inertia)"); ax.set_ylabel(f"axis 2 ({share[1]:.0f}%)")
        ax.set_title(title, fontsize=10)
        ax.text(0.02, 0.97, f"total inertia = {ca['inertia'].sum():.3f}", transform=ax.transAxes, fontsize=8, color=MUTED, va="top")
    plt.tight_layout()
    style.save(fig, "ch03-ca-map.png")


def mca_coordinates():
    a = active_customers()
    cols = ["acquisition_channel", "city", "age_group", "order_tier", "welcome_offer", "repurchase_12m"]
    D = pd.get_dummies(a[cols].astype(str), dtype=float)
    mca = correspondence_analysis(D.values)
    return cols, D, mca


def mca_map():
    cols, D, mca = mca_coordinates()
    G = mca["G"][:, :2]
    share = 100 * mca["inertia"] / mca["inertia"].sum()
    family = [next(v for v in cols if m.startswith(v + "_")) for m in D.columns]
    colors = {"acquisition_channel": BLUE, "order_tier": VIOLET, "welcome_offer": ORANGE, "repurchase_12m": AQUA,
              "age_group": RED, "city": MUTED}
    fig, ax = plt.subplots(figsize=(8.6, 5.8))
    moved = {"offer=0": (-48, 8), "offer=1": (-48, -14), "repurchase=0": (6, 6), "repurchase=1": (6, -14), "Website": (8, -16),
             "age 30-39": (-72, 6), "Shop": (6, -16)}
    for m, (x, y), fam in zip(D.columns, G, family):
        col = colors[fam]
        if fam == "city":
            ax.scatter(x, y, color=col, s=18, alpha=0.7, zorder=2)
            continue
        ax.scatter(x, y, color=col, s=44, zorder=3)
        name = (m.replace("acquisition_channel_", "").replace("order_tier_", "").replace("welcome_offer_", "offer=")
                 .replace("repurchase_12m_", "repurchase=").replace("age_group_", "age "))
        ax.annotate(name, (x, y), xytext=moved.get(name, (6, 6)), textcoords="offset points", color=col, fontsize=9, fontweight="bold")
    first_city = family.index("city")
    ax.annotate("gray points: the city categories\n(small groups, unstable positions)", (G[first_city, 0], G[first_city, 1]),
                xytext=(26, 30), textcoords="offset points", color=MUTED, fontsize=8)
    ax.axhline(0, color=style.AXIS, lw=0.8); ax.axvline(0, color=style.AXIS, lw=0.8)
    ax.set_xlabel(f"axis 1 ({share[0]:.0f}% of the inertia)"); ax.set_ylabel(f"axis 2 ({share[1]:.0f}%)")
    ax.set_title("MCA: channel / order value on axis 1, offer / repurchase on axis 2")
    style.save(fig, "ch03-mca-map.png")


# ---------- section 3.5: discriminant analysis ----------
def lda_boundaries():
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis, QuadraticDiscriminantAnalysis
    from matplotlib.colors import ListedColormap
    sim, truth, Zs = simulated_data()
    xx, yy = np.meshgrid(np.linspace(-1.9, 2.9, 400), np.linspace(-1.5, 3.9, 400))
    grid = np.c_[xx.ravel(), yy.ravel()]
    colors = [BLUE, ORANGE, AQUA]
    background = ListedColormap(["#d3e3f8", "#fbd9cd", "#c8ecdf"])
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.6), sharey=True)
    for ax, model, name in [(axes[0], LinearDiscriminantAnalysis(), "LDA: straight boundaries"),
                            (axes[1], QuadraticDiscriminantAnalysis(), "QDA: curved boundaries")]:
        model.fit(Zs, truth)
        ax.contourf(xx, yy, model.predict(grid).reshape(xx.shape), levels=[-0.5, 0.5, 1.5, 2.5], cmap=background)
        for k, col in enumerate(colors):
            ax.scatter(*Zs[truth == k].T, s=6, color=col, alpha=0.8, edgecolor="none")
        ax.set_title(f"{name} (accuracy {100 * model.score(Zs, truth):.1f}%)", fontsize=10)
        ax.set_xlabel("orders per year (standardized)")
        ax.grid(False)
    axes[0].set_ylabel("average order value (standardized)")
    for k, (x, y, name) in enumerate([(-1.0, -1.44, "occasional"), (1.7, -1.35, "loyal"), (-0.75, 3.5, "gifts")]):
        axes[1].text(x, y, name, color=colors[k], fontsize=9, fontweight="bold", ha="center")
    plt.tight_layout()
    style.save(fig, "ch03-lda-boundaries.png")


FIGS = {f.__name__: f for f in [survey_correlations, pca_2d, pca_scree_biplot, fa_rotation, kmeans_iterations, choosing_k, dendrogram_figure, moons, customer_segments, ca_map, mca_map, lda_boundaries]}

if __name__ == "__main__":
    for name in (sys.argv[1:] or FIGS):
        FIGS[name]()
