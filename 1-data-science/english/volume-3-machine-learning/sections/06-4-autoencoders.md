## 6.4 Autoencoders, and a comparison of the methods

The isolation forest measures how easy it is to *isolate* a point. An **autoencoder** follows the opposite logic: it learns to *reproduce* its inputs after compressing them, and we call abnormal whatever it fails to reproduce. This section presents the idea, its exact link with PCA, an example with `scikit-learn`, and its pitfalls. It ends with the **honest comparison** of all the methods of the chapter.

```python hide
from sklearn.decomposition import PCA
from sklearn.neural_network import MLPRegressor
from scipy.stats import rankdata

print("validation set (defined at the start of the chapter):", len(valid), "orders including", int(y_val.sum()), "frauds")
```
<!--output-->
```text
validation set (defined at the start of the chapter): 32000 orders including 246 frauds
```

### 6.4.1 The idea: compress, then reconstruct

An **autoencoder** is a neural network made of two parts:

- an **encoder** $f$ that turns an order $x\in\mathbb R^p$ into a small summary $z=f(x)\in\mathbb R^q$ with $q<p$ (the **bottleneck**);
- a **decoder** $g$ that reconstructs $\hat x=g(z)$, of the same size as $x$.

It is trained to minimize the **reconstruction error** $\sum_i\lVert x_i-g(f(x_i))\rVert^2$ on data, **without any label**. Since the bottleneck is narrow, the network cannot copy its inputs: it has to retain what is **typical** (the regularities of most orders). A normal order is reconstructed well, with a small error. An order that does not follow these regularities is reconstructed badly: its **reconstruction error** is large, and that is our **anomaly score**.

> 💡 **The portrait artist.** An artist who is shown a face for three seconds remembers the usual features (two eyes, a nose, a mouth) and draws an average face that looks right. If the face has three eyes, the drawing will not reproduce them: the gap between the face and the drawing gives the anomaly away. This only works if the artist's memory is **limited**: with a perfect memory, they would copy the third eye too.

### 6.4.2 PCA is a linear autoencoder

If the encoder and the decoder are **linear**, finding the best matrices amounts to finding the rank-$q$ approximation of the data table that is closest in the least squares sense. The **Eckart-Young theorem** (Volume I, section 1.1.4 on the singular value decomposition) says that this best approximation is the projection onto the first $q$ principal directions: this is exactly **PCA** (Volume II, section 3.1, and in particular 3.1.7 on compression and reconstruction). A linear autoencoder is therefore nothing but a PCA; nonlinear autoencoders generalize it to curved surfaces.

**Worked by hand.** Let us go back to the two standardized variables with correlation $\rho=0.9$ of section 6.2.2. The principal directions are $(1,1)/\sqrt2$ (variance $\lambda_1=1.9$) and $(1,-1)/\sqrt2$ (variance $\lambda_2=0.1$). With a single component ($q=1$), each point is reconstructed by its projection onto $(1,1)/\sqrt2$.

- The point $x=(2,2)$ is **on** this direction: its reconstruction is exact, **error 0**.
- The point $x=(2,-2)$ is **perpendicular** to it: the projection is zero, the reconstruction is the origin, and the squared error is $\lVert x\rVert^2=8$. Its coordinate on the second direction is $y_2=(2+2)/\sqrt2=2.83$, hence $y_2^2=8$.

This is the same verdict as Mahalanobis (section 6.2.2, where the two points had squared distances 4.21 and 80), and the link is exact: $d_M^2=\sum_j y_j^2/\lambda_j$, which for the second point gives $8/0.1=80$. The reconstruction error of PCA keeps only the components that were **left out**, **without dividing them by their variance** ($8$ instead of $80$). The Mahalanobis distance weights them by the inverse of their variance: it is more sensitive to the small directions.

Let us apply this to our transactions, reconstructing them with $k=1$ to $9$ components. The number of components plays the role of the size of the bottleneck; we **choose it on the validation set**, and then look at what the test set gives:

```python hide
def ap_pca(k):
    pca = PCA(n_components=k).fit(Z_train)
    err = lambda Z: ((Z - pca.inverse_transform(pca.transform(Z))) ** 2).sum(axis=1)
    return average_precision_score(y_val, err(Z_val)), average_precision_score(y_test, err(Z_test)), err
results_pca = {k: ap_pca(k) for k in range(1, 10)}
k_pca = max(results_pca, key=lambda k: results_pca[k][0])
evaluate("PCA (reconstruction error)", results_pca[k_pca][2](Z_test))
print("AP by number of components (validation | test):", {k: (round(v[0], 3), round(v[1], 3)) for k, v in results_pca.items()})
print("number of components chosen on the validation set:", k_pca, "| share of variance of this component:", round(float(PCA(n_components=k_pca).fit(Z_train).explained_variance_ratio_.sum()), 3))
```
<!--output-->
```text
AP by number of components (validation | test): {1: (0.364, 0.391), 2: (0.139, 0.141), 3: (0.052, 0.045), 4: (0.05, 0.046), 5: (0.052, 0.046), 6: (0.036, 0.046), 7: (0.043, 0.056), 8: (0.038, 0.048), 9: (0.016, 0.017)}
number of components chosen on the validation set: 1 | share of variance of this component: 0.128
```

The result is counterintuitive: **the best PCA is the one that keeps a single component**, and the quality collapses after that (on the test set, the average precision goes from 0.39 for one component to 0.14 for two, then to 0.02-0.06 for three or more, against a floor of 0.008). The validation set chooses the same value, one component, even though it explains only **12.8%** of the variance: our ten features are weakly correlated with one another, so there is little linear structure to compress, and the reconstruction error with one component is almost the sum of the squares of the ten standardized features, that is, a distance to the center (close to the classical z-score of section 6.2.1). With few components, the reconstruction error aggregates many directions: it is large as soon as the order departs from the main pattern. With more components, the model becomes able to reconstruct the **directions in which the frauds lie** as well: the anomaly "hides" in the learned subspace. This is the **central pitfall of reconstruction**: *a model that is too rich also reconstructs the anomalies*, so its capacity must be **constrained**.

### 6.4.3 A nonlinear autoencoder with `scikit-learn`

`scikit-learn` has no autoencoder library, but a regression neural network (`MLPRegressor`) trained to predict **its own inputs** is one: hidden layers of decreasing then increasing sizes, with a bottleneck in the middle. The network below has three hidden layers of 6, 3, and 6 neurons (a bottleneck of 3 for 10 features):

```python
from sklearn.neural_network import MLPRegressor

ae = MLPRegressor(hidden_layer_sizes=(6, 3, 6), activation="tanh", max_iter=100, random_state=0)
ae.fit(Z_train[reference], Z_train[reference])                     # learn to reconstruct its own inputs
error = ((ae.predict(Z_test) - Z_test) ** 2).sum(axis=1)           # reconstruction error = anomaly score
```

Three choices of method deserve attention:

- **The training data are contaminated.** The network is trained on orders that contain about 0.8% of frauds. As long as they are rare, it treats them as noise and does not learn them; if they were numerous, it would learn to reconstruct them.
- **The features must be standardized**, otherwise the features with the largest scale dominate the reconstruction error.
- **The architecture is a setting that must not be tried out on the test set.** It is very tempting to try several sizes, look at which one gives the best average precision on the test set, and present it as the result. This is exactly the methodological mistake that chapter 1 condemns (section 1.4): the test set would have been used to choose, so it would no longer measure anything. We therefore use the **validation set** defined above.

We compare five architectures, each trained with **four random seeds** (the result of a network depends on its initialization), on the reference sample. For each seed, the reconstruction error is scaled with the mean and the standard deviation of the error **on the validation set** (no information from the test set), then the four scores are averaged: this is a small **committee** of networks.

```python hide
architectures = {"(2,)": (2,), "(5,)": (5,), "(6, 3, 6)": (6, 3, 6), "(16, 8, 16)": (16, 8, 16), "(64, 32, 64)": (64, 32, 64)}
res_ae = {}
for name, h in architectures.items():
    val_s, test_s, ap_val, ap_test = [], [], [], []
    for seed in range(4):
        network = MLPRegressor(hidden_layer_sizes=h, activation="tanh", max_iter=100, random_state=seed).fit(Z_train[reference], Z_train[reference])
        e_val = ((network.predict(Z_val) - Z_val) ** 2).sum(axis=1)
        e_test = ((network.predict(Z_test) - Z_test) ** 2).sum(axis=1)
        mu_e, sd_e = e_val.mean(), e_val.std()
        val_s.append((e_val - mu_e) / sd_e); test_s.append((e_test - mu_e) / sd_e)
        ap_val.append(average_precision_score(y_val, e_val)); ap_test.append(average_precision_score(y_test, e_test))
    res_ae[name] = dict(ap_val=ap_val, ap_test=ap_test, committee_val=average_precision_score(y_val, np.mean(val_s, axis=0)),
                        committee_test=average_precision_score(y_test, np.mean(test_s, axis=0)), score_test=np.mean(test_s, axis=0))
choice = max(res_ae, key=lambda n: res_ae[n]["committee_val"])
evaluate("Autoencoder (committee of 4)", res_ae[choice]["score_test"])
for name, r in res_ae.items():
    print(f"{name:14s} AP by seed (test) {np.round(r['ap_test'], 3)} | committee: validation {r['committee_val']:.3f}, test {r['committee_test']:.3f}")
print("architecture chosen on the validation set:", choice)
fig, ax = plt.subplots(1, 2, figsize=(11.5, 3.9))
ks = list(results_pca)
ax[0].plot(ks, [results_pca[k][0] for k in ks], "o--", color=ORANGE, lw=1.5, label="validation set")
ax[0].plot(ks, [results_pca[k][1] for k in ks], "o-", color=BLUE, lw=2, label="test set")
ax[0].axhline(y_test.mean(), color=MUTED, ls=":", lw=1); ax[0].set_ylim(-0.03, 0.42); ax[0].text(3.0, -0.022, "floor of a random score (prevalence = 0.8%)", color=MUTED, fontsize=8)
ax[0].set_xlabel("number of components kept"); ax[0].set_ylabel("average precision (AP)"); ax[0].set_title("PCA: more components, less detection", fontsize=10); ax[0].legend(frameon=False, fontsize=8)
for i, (name, r) in enumerate(res_ae.items()):
    ax[1].scatter([i] * 4, r["ap_test"], s=16, color=MUTED, zorder=2, label="one seed (test)" if i == 0 else None)
    ax[1].scatter([i], [r["committee_test"]], marker="D", s=50, color=BLUE, zorder=3, label="committee of 4 (test)" if i == 0 else None)
    ax[1].scatter([i], [r["committee_val"]], marker="D", s=50, facecolors="none", edgecolors=ORANGE, lw=1.6, zorder=3, label="committee of 4 (validation)" if i == 0 else None)
ax[1].set_xticks(range(5)); ax[1].set_xticklabels(list(res_ae)); ax[1].set_xlabel("hidden layers of the network"); ax[1].set_ylabel("average precision (AP)")
ax[1].set_title("Autoencoder: an unstable architecture", fontsize=10); ax[1].legend(frameon=False, fontsize=8, loc="upper right")
plt.tight_layout(); plt.savefig("figures/ch06-autoencoder.png", dpi=200, bbox_inches="tight"); plt.close()
```
<!--output-->
```text
(2,)           AP by seed (test) [0.317 0.32  0.235 0.351] | committee: validation 0.285, test 0.323
(5,)           AP by seed (test) [0.068 0.176 0.109 0.14 ] | committee: validation 0.144, test 0.136
(6, 3, 6)      AP by seed (test) [0.368 0.238 0.491 0.479] | committee: validation 0.478, test 0.526
(16, 8, 16)    AP by seed (test) [0.135 0.127 0.087 0.126] | committee: validation 0.169, test 0.152
(64, 32, 64)   AP by seed (test) [0.323 0.39  0.326 0.357] | committee: validation 0.324, test 0.369
architecture chosen on the validation set: (6, 3, 6)
```

![Left: average precision of PCA by number of components kept, on the validation set (orange, dashed) and the test set (blue). Right: average precision of five autoencoder architectures: the small gray points are the four individual seeds (test set), the blue diamond is the committee of four networks (test), and the empty orange diamond is the same committee on the validation set.](figures/ch06-autoencoder.png)

What the figure on the right shows is instructive and **cannot be summed up in a simple rule**:

- **The seeds matter.** For the architecture (6, 3, 6), the average precision of the four networks ranges from **0.24 to 0.49**: the same model, trained four times, gives detectors of very different quality. A single autoencoder is a lottery.
- **The committee stabilizes.** For all five architectures, averaging the four scores gives a better result than the four networks do on average; for (6, 3, 6), it even beats **each** of the four networks: **0.53 on the test set**.
- **Capacity is not monotonic.** The architecture (6, 3, 6) (committee at 0.53) does better than (5,) and (16, 8, 16) (committees at 0.14 and 0.15), but larger is not better (the network (64, 32, 64) gives 0.37), and neither is smaller ((2,) gives 0.32). We have **no simple explanation** for this lack of monotonicity. One natural hypothesis, that training was too short (100 iterations), is **ruled out**: when the two worst architectures are allowed 400 iterations, the average precision does not change (workbook, application 6.5). Networks converge to different solutions depending on their initialization and their size, and a network is not good or bad *on principle*.
- **The validation set points to the right architecture.** The one it chooses, (6, 3, 6), is also the best on the test set: we can therefore report its result as an honest estimate (no information from the test set was used to choose).

This last point still calls for a caveat: **a labeled validation set** (here 246 frauds) is needed to choose. An unsupervised detector does not need labels to *work*, but it needs them to *be tuned*. A few hundred confirmed examples are enough, and the owner has them after a few months.

> ⚠️ **The pitfalls of the autoencoder.**
> - *A bottleneck that is too wide*: the network copies everything, including the anomalies (small error everywhere).
> - *Training data that are too contaminated*: the network learns to reconstruct the frauds.
> - *Instability from one seed to another*: always **average several networks**.
> - *A score that adds up errors of features of different scales or kinds* (continuous, binary): rare binary features weigh heavily when they take their rare value. Standardizing does not solve everything.

### 6.4.4 The PyTorch version

In practice, autoencoders are usually written with a deep learning library, which allows richer architectures (convolutions for images, recurrent layers for sequences), batch training on a graphics card, and fine control of the optimization (early stopping, regularization). Here is the PyTorch equivalent of the previous network. **This code is not run in this book**: PyTorch is not installed in the environment that produced the outputs.

```python noexec
import torch
from torch import nn

autoencoder = nn.Sequential(
    nn.Linear(10, 6), nn.Tanh(), nn.Linear(6, 3), nn.Tanh(),     # encoder: 10 -> 3
    nn.Linear(3, 6), nn.Tanh(), nn.Linear(6, 10))                 # decoder: 3 -> 10
optimizer = torch.optim.Adam(autoencoder.parameters(), lr=1e-3)
X_train_t = torch.tensor(Z_train[reference], dtype=torch.float32)
for epoch in range(100):
    optimizer.zero_grad()
    loss = ((autoencoder(X_train_t) - X_train_t) ** 2).sum(dim=1).mean()   # reconstruction error
    loss.backward(); optimizer.step()
```

> *Not run.* The figures quoted in this section come exclusively from `MLPRegressor`; the PyTorch code above is given as an illustration.

### 6.4.5 Comparing the methods honestly

We now have all the methods. So as not to fool ourselves, let us recall the protocol: all the unsupervised methods were fitted **without labels** on the training set; their settings were **chosen on the validation set** (number of neighbors, number of neighbors of the LOF, number of components of the PCA, architecture of the autoencoder) or **fixed in advance** with no tuning (z-scores, Mahalanobis, 200 trees for the isolation forest); the test set was only used to judge them. The last row is a **combination** fixed in advance, with no tuning at all: we rank the orders with each of the three detectors from different families (neighbors, isolation forest, autoencoder) and take the **mean of the ranks**.

```python hide
rank = lambda s: rankdata(s) / len(s)
evaluate("Mean rank (3 families)", rank(S[name_knn]) + rank(S["Isolation forest"]) + rank(S["Autoencoder (committee of 4)"]))
methods = ["Gradient boosting (supervised)", "Classical z-score", "Mahalanobis", "Robust Mahalanobis (MCD)", name_knn, name_lof,
           "Isolation forest", "PCA (reconstruction error)", "Autoencoder (committee of 4)", "Mean rank (3 families)"]
```

```python hide-code
print(table(methods).to_string())
```
<!--output-->
```text
                                  AUC     AP  precision at k  recall type 1  recall type 2
Gradient boosting (supervised)  0.971  0.646           0.616          0.716          0.631
Classical z-score               0.939  0.433           0.452          0.457          0.477
Mahalanobis                     0.946  0.382           0.356          0.198          0.615
Robust Mahalanobis (MCD)        0.949  0.410           0.404          0.235          0.677
Nearest neighbors (k = 30)      0.959  0.460           0.432          0.259          0.692
LOF (k = 300)                   0.944  0.492           0.493          0.519          0.492
Isolation forest                0.937  0.332           0.342          0.123          0.677
PCA (reconstruction error)      0.946  0.391           0.363          0.198          0.615
Autoencoder (committee of 4)    0.962  0.526           0.514          0.519          0.677
Mean rank (3 families)          0.958  0.438           0.404          0.259          0.662
```

```python hide
order_ap = sorted(methods, key=lambda n: R[n]["AP"])
fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.3), gridspec_kw={"width_ratios": [1.15, 1]}, sharey=True)
colors = [BLUE if n.startswith("Gradient") else (AQUA if n.startswith("Mean rank") else ORANGE) for n in order_ap]
ax[0].barh(range(len(order_ap)), [R[n]["AP"] for n in order_ap], color=colors)
ax[0].axvline(y_test.mean(), color=MUTED, ls=":", lw=1); ax[0].set_yticks(range(len(order_ap))); ax[0].set_yticklabels(order_ap, fontsize=8.5)
ax[0].set_xlabel("average precision (AP)"); ax[0].set_title("Overall quality (blue: supervised; green: combination)", fontsize=10)
ax[1].scatter([R[n]["recall1"] for n in order_ap], range(len(order_ap)), color=ORANGE, s=42, label="type 1 (new account)")
ax[1].scatter([R[n]["recall2"] for n in order_ap], range(len(order_ap)), color=VIOLET, s=42, marker="s", label="type 2 (account takeover)")
ax[1].set_xlim(0, 1); ax[1].set_xlabel("share of the frauds of this type among the 180 alerts"); ax[1].set_title("Who finds what?", fontsize=10); ax[1].legend(frameon=False, fontsize=8, loc="upper left")
for a in ax: a.grid(axis="y", visible=False)
plt.tight_layout(); plt.savefig("figures/ch06-comparison.png", dpi=200, bbox_inches="tight"); plt.close()
best_unsup = max([n for n in methods if not n.startswith("Gradient") and not n.startswith("Mean rank")], key=lambda n: R[n]["AP"])
print("best unsupervised method (AP):", best_unsup, round(R[best_unsup]["AP"], 3))
print("supervised:", round(R["Gradient boosting (supervised)"]["AP"], 3), "| combination:", round(R["Mean rank (3 families)"]["AP"], 3))
```
<!--output-->
```text
best unsupervised method (AP): Autoencoder (committee of 4) 0.526
supervised: 0.646 | combination: 0.438
```

![Left: average precision of each method (the dotted line is the floor of a random score). Right: for each method, the share of the type 1 frauds (orange circles) and type 2 frauds (violet squares) found among the 180 alerts of the budget.](figures/ch06-comparison.png)

What can we read in this table?

1. **Supervised learning wins when we have labels**: average precision of 0.65, against 0.53 for the best unsupervised detector (the committee of autoencoders) and 0.49 for the tuned LOF. The gap is the price of not knowing the fraud: it is modest, and the supervised detector will struggle with a brand new fraud.
2. **The unsupervised methods do far better than chance** (floor at 0.008): an average precision of 0.33 to 0.53 is 41 to 65 times better.
3. **They do not find the same frauds.** Mahalanobis, the neighbors, the isolation forest, and PCA mostly find type 2 (from 0.62 to 0.69, against 0.12 to 0.26 for type 1); the classical z-score balances them (0.46 and 0.48); the **two best unsupervised detectors, the committee of autoencoders (0.52 and 0.68) and the tuned LOF (0.52 and 0.49), find both types well**.
4. **The best detectors are also the most delicate to tune.** The LOF is at 0.11 with 10 neighbors and 0.49 with 300; the architecture (5,) gives 0.14 and (6, 3, 6) gives 0.53. The simple methods (the classical z-score at 0.43, the neighbors at 0.46) are much less sensitive to their settings. Sophistication can pay off, but **only if you have a validation set for tuning**, and it is better to **try the simple methods first**.
5. **A combination is not magic.** The mean rank of three families (neighbors, isolation forest, autoencoder) reaches an average precision of 0.44: **less** than its best member (the committee of autoencoders, 0.53). The other two members, which find type 1 badly, pull the average ranking down. A combination helps when its members are of comparable quality and truly complementary; it does not replace measurement.

> ⚠️ **The limits of this comparison.** (i) The data are **simulated**: the frauds were made in a certain way, and the rankings could change on real frauds. (ii) There is a single test set, with 146 frauds: differences of a few hundredths are not significant (another seed for the split would change some ranks). (iii) The detectors are compared only at the **same alert budget** and with a simple cost structure. (iv) None is evaluated on a drift over time, which is the real challenge of real fraud.

In practice, what to take away from this chapter is an approach more than a method:

- **start simple** (distance to the neighbors or Mahalanobis, plus a supervised reference model if you have labels);
- **evaluate under imbalance** with the AP, the recall at the budget, and the cost, never with accuracy;
- **do not tune on the test set**: keep a labeled validation set, even a small one;
- **test combinations** of families of detectors, without assuming that they help (see above), and use their scores as input features of a supervised model when labels exist;
- **monitor over time**: fraud evolves, and so does the quality of the detector (a regular check on the confirmed alerts will show it);
- remember that a detector only produces **leads**: the last word belongs to a human check, whose time is the real budget.

> ✅ **Key takeaways.**
> - An **autoencoder** learns to reconstruct normal data through a narrow bottleneck; the **reconstruction error** is the anomaly score. When it is linear, it is **equivalent to PCA**.
> - A model that is too rich also reconstructs the anomalies: the **capacity must be constrained** (few components, narrow bottleneck), and the right setting is **chosen on a validation set**, never on the test set.
> - A single network is unstable from one seed to another: we **average a committee**.
> - Each method finds different frauds; supervised learning is the best when labels exist; a naive **combination** does not necessarily beat its best member.
> - Comparisons on a simulated dataset and a single test set are **indications**, not laws.

> 📒 **Practice.** Workbook, chapter 6: applications 6.5 and 6.6, exercises 6.10 to 6.12.
