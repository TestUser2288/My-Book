## 6.2 Statistical methods, distances, and densities

The oldest methods of anomaly detection rest on a simple idea: **an observation is suspicious if it is far from the others**. The whole art lies in defining "far". This section presents four increasingly refined definitions: the distance **to the median**, the distance that **takes correlations into account** (Mahalanobis), the distance **to the nearest neighbors**, and the distance **relative to the local density** (LOF). These methods never use the label: they learn what a "normal" order is from the features alone.

```python hide
from scipy.stats import norm, chi2
from sklearn.neighbors import NearestNeighbors, LocalOutlierFactor
from sklearn.covariance import MinCovDet

def table(names):
    """Table of results (at a fixed budget) for a list of methods."""
    d = pd.DataFrame({n: R[n] for n in names}).T
    d = d.rename(columns={"recall1": "recall type 1", "recall2": "recall type 2", "Pk": "precision at k"})
    return d[["AUC", "AP", "precision at k", "recall type 1", "recall type 2"]].round(3)
```

### 6.2.1 The z-score, and why it sometimes has to be made robust

The **z-score** of a value $x$ measures its distance from the mean in standard deviations: $z=(x-\bar x)/s$. A value whose $|z|$ exceeds 3 is considered abnormal. But the mean and the standard deviation are themselves **sensitive to anomalies**.

Take seven order amounts from the same account: 12, 15, 14, 13, 16, 15, and **480** dollars. The mean is \$80.70 and the standard deviation \$176.10: the anomaly has inflated the two measures that were supposed to spot it. Its z-score is only $(480-80.7)/176.1=\mathbf{2.27}$, **below the usual threshold of 3**: the classical z-score does not see the \$480 order. This is the phenomenon of **masking**: the anomaly hides behind its own influence.

The remedy is to replace the mean with the **median** and the standard deviation with the **median absolute deviation** (MAD):

$$\mathrm{MAD}=\operatorname{median}\bigl(|x_i-\operatorname{median}(x)|\bigr),\qquad z^{\text{rob}}=\frac{x-\operatorname{median}(x)}{1.4826\ \mathrm{MAD}}.$$

On our seven amounts: the median is 15, the absolute deviations from 15 are 3, 0, 1, 2, 1, 0, and 465, sorted 0, 0, 1, 1, 2, 3, 465, with median **1**. The MAD is 1 and the robust z-score of 480 is $465/(1.4826\times1)\approx\mathbf{314}$: the anomaly jumps out. The median and the MAD hardly move when we add an extreme value: they are said to be **robust**.

> 📐 **Where does the constant 1.4826 come from?** It makes the MAD comparable to a standard deviation. For a normal distribution $\mathcal N(\mu,\sigma^2)$, half of the values lie within $a\sigma$ of the median, where $a$ satisfies $P(|Z|\le a)=\tfrac12$, that is, $a=\Phi^{-1}(0.75)\approx 0.6745$. So $\mathrm{MAD}\approx0.6745\,\sigma$ and $\sigma\approx\mathrm{MAD}/0.6745=1.4826\ \mathrm{MAD}$.

```python hide
x = np.array([12, 15, 14, 13, 16, 15, 480.])
print("mean", round(x.mean(), 1), "| standard deviation", round(x.std(ddof=1), 1), "| z of 480:", round((480 - x.mean()) / x.std(ddof=1), 2))
med = np.median(x); mad_x = np.median(np.abs(x - med))
print("median", med, "| MAD", mad_x, "| robust z of 480:", round((480 - med) / (1.4826 * mad_x), 1))
print("MAD of a standard normal distribution (simulation, 1 million draws):", round(float(np.median(np.abs(np.random.default_rng(0).normal(size=1_000_000)))), 4), "; Phi^-1(0.75) =", round(float(norm.ppf(0.75)), 4), "; 1/0.6745 =", round(1 / float(norm.ppf(0.75)), 4))
```
<!--output-->
```text
mean 80.7 | standard deviation 176.1 | z of 480: 2.27
median 15.0 | MAD 1.0 | robust z of 480: 313.6
MAD of a standard normal distribution (simulation, 1 million draws): 0.6757 ; Phi^-1(0.75) = 0.6745 ; 1/0.6745 = 1.4826
```

**Several variables.** Our orders have ten features. For a continuous or count variable, we compute the z-score of each variable, then add up the absolute values: a fraud that is *moderately* strange on several variables gets a high score, even if no single variable exceeds the threshold. Binary variables (unknown device, foreign IP) have no meaningful z-score; here we use only the six continuous or count variables: amount, distance between the addresses, number of orders in the last 24 hours, age of the account, time since the last order, and number of items (on a logarithmic scale for the amount, the distance, the age of the account, and the time since the last order, because they are very skewed: chapter 4, section 4.1).

> ⚠️ **The zero-MAD pitfall.** If more than half of the values are equal (and therefore equal to the median), the MAD is **zero** and the robust z-score is undefined. This is exactly the case of the number of orders in the last 24 hours: **74%** of the orders have no other order from the same account in the previous 24 hours, so the median is 0 and the MAD is 0. If we ignore this variable (or leave it at zero), the "robust" detector becomes blind to **bursts of orders**, which are precisely the sign of account takeovers. A classical solution, when the MAD is zero, is to use the **mean absolute deviation** from the median multiplied by 1.2533 (the constant that makes it comparable to a standard deviation for a normal distribution: $E|X-\mu|=\sigma\sqrt{2/\pi}$, so $\sigma\approx1.2533\,E|X-\mu|$).

```python hide
cont = ["log_amount", "log_distance", "orders_24h", "log_account_age", "log_hours_since", "items"]
mu, sd = X_train[cont].mean(), X_train[cont].std()
med = X_train[cont].median(); deviations = (X_train[cont] - med).abs(); mad = deviations.median()
fallback_scale = pd.Series(np.where(mad > 0, 1.4826 * mad, 1.2533 * deviations.mean()), index=cont)
z_classical = ((X_test[cont] - mu) / sd).abs()
z_mad = ((X_test[cont] - med) / (1.4826 * mad).replace(0, np.nan)).abs().fillna(0)      # variable with zero MAD: no contribution
z_fallback = ((X_test[cont] - med) / fallback_scale).abs()
evaluate("Classical z-score", z_classical.sum(axis=1).values)
evaluate("Robust z-score (MAD only)", z_mad.sum(axis=1).values)
evaluate("Robust z-score (with fallback)", z_fallback.sum(axis=1).values)
print("share of orders with no other order in the previous 24 h:", round(float((X_train["orders_24h"] == 0).mean()), 3), "| variables with zero MAD:", [c for c in cont if mad[c] == 0])
print(table(["Classical z-score", "Robust z-score (MAD only)", "Robust z-score (with fallback)"]).to_string())
```
<!--output-->
```text
share of orders with no other order in the previous 24 h: 0.743 | variables with zero MAD: ['orders_24h']
                                  AUC     AP  precision at k  recall type 1  recall type 2
Classical z-score               0.939  0.433           0.452          0.457          0.477
Robust z-score (MAD only)       0.890  0.296           0.349          0.568          0.169
Robust z-score (with fallback)  0.930  0.331           0.342          0.222          0.600
```

The three variants give **very different** results (average precision AP, and share of the frauds of each type found among the 180 alerts):

| z-score (sum of the deviations) | AP | recall type 1 | recall type 2 |
|---|---:|---:|---:|
| classical | 0.433 | 0.46 | 0.48 |
| robust, MAD only | 0.296 | 0.57 | 0.17 |
| robust, with fallback | 0.331 | 0.22 | 0.60 |

We should not conclude that "robust" is a flaw, but that **choosing the scale amounts to choosing the weight of each variable**. The MAD alone ignores bursts of orders (the variable with zero MAD): it finds type 1 frauds (new account) well but few of type 2 (account takeover). The fallback gives bursts a narrow scale (0.38, against 0.8 to 1.5 for the other variables): the slightest excess of orders weighs heavily, account takeovers stand out, and type 1 frauds fade into the background. The classical z-score, with its wide scales, balances the two. Here the contamination (0.8%) is too low to distort the mean and the standard deviation noticeably, which explains why the classical version does well. Robustness is an **insurance policy**: it costs a little when there is no accident, and it saves you when there is one.

One fundamental flaw remains: the z-score looks at **each variable separately**. An order can have an ordinary amount, an ordinary hour, and an ordinary distance, and still be unusual because of the **combination** (for example, a small amount, at night, from a two-day-old account). The next section takes these relationships into account.

### 6.2.2 The Mahalanobis distance

Consider two correlated variables, for example the amount and the number of items: large orders usually contain more items. A point (large order, few items) is unusual *because it goes against the correlation*, without being extreme on any variable. The Euclidean distance does not see it; the **Mahalanobis distance** does, because it measures the deviation while taking the shape of the cloud into account:

$$d_M^2(x)=(x-\mu)^\top\Sigma^{-1}(x-\mu),$$

where $\mu$ is the vector of means and $\Sigma$ the covariance matrix.

**Worked by hand.** Two standardized variables (mean 0, variance 1) with correlation $\rho=0.9$: $\Sigma=\begin{pmatrix}1&0.9\\0.9&1\end{pmatrix}$, with inverse $\Sigma^{-1}=\dfrac{1}{0.19}\begin{pmatrix}1&-0.9\\-0.9&1\end{pmatrix}$ (the determinant is $1-0.81=0.19$). Let us compare two points at the same Euclidean distance from the origin:

- $x=(2,\,2)$, which follows the correlation: $d_M^2=\dfrac{1}{0.19}\bigl(4-2\times0.9\times4+4\bigr)=\dfrac{0.8}{0.19}\approx\mathbf{4.21}$;
- $x=(2,\,-2)$, which goes against it: $d_M^2=\dfrac{1}{0.19}\bigl(4+2\times0.9\times4+4\bigr)=\dfrac{15.2}{0.19}=\mathbf{80}$.

Both points are at Euclidean distance $\sqrt 8$ from the origin, but one is perfectly ordinary and the other extremely rare. Mahalanobis says that the first is inside the cloud and the second far outside it.

> 📐 **Why this formula, and which threshold?** Write the Cholesky decomposition $\Sigma=LL^\top$ and set $y=L^{-1}(x-\mu)$. If $x\sim\mathcal N(\mu,\Sigma)$, then $y\sim\mathcal N(0,I_p)$: we have "whitened" the variables, which become independent with variance 1. Now $y^\top y=(x-\mu)^\top L^{-\top}L^{-1}(x-\mu)=(x-\mu)^\top\Sigma^{-1}(x-\mu)=d_M^2$. It is therefore a sum of $p$ squares of independent standard normal variables, which follows a **$\chi^2$ distribution with $p$ degrees of freedom**. A point is "to be rejected" at the 99.9% level if $d_M^2$ exceeds the 0.999 quantile of this distribution: 13.8 for $p=2$, 29.6 for $p=10$ (our ten features).

This theory assumes Gaussian data, which is not the case of our orders (some variables are binary, others very skewed). On the test set, **2.3%** of the normal orders exceed the threshold of 29.6, whereas the theory would predict 0.1%. The theoretical threshold is therefore **not calibrated**; we do not use it to decide, but we do use the distance to **rank** (we keep the 180 orders with the largest distance).

```python hide
S2 = np.array([[1, 0.9], [0.9, 1]]); S2i = np.linalg.inv(S2)
for p in [np.array([2., 2.]), np.array([2., -2.])]:
    print("point", p, "| Euclidean distance^2:", p @ p, "| Mahalanobis^2:", round(float(p @ S2i @ p), 2))
print("0.999 quantiles of the chi-square: p=2 ->", round(float(chi2.ppf(0.999, 2)), 1), "; p=10 ->", round(float(chi2.ppf(0.999, 10)), 1))
precision_train = np.linalg.inv(np.cov(Z_train.T))
d2_test = np.einsum("ij,jk,ik->i", Z_test, precision_train, Z_test)
threshold = chi2.ppf(0.999, 10)
evaluate("Mahalanobis", d2_test)
print("normal orders above the theoretical threshold:", round(100 * float((d2_test[y_test == 0] > threshold).mean()), 1), "% (theory: 0.1%); frauds above it:", round(100 * float((d2_test[y_test == 1] > threshold).mean()), 1), "%")
```
<!--output-->
```text
point [2. 2.] | Euclidean distance^2: 8.0 | Mahalanobis^2: 4.21
point [ 2. -2.] | Euclidean distance^2: 8.0 | Mahalanobis^2: 80.0
0.999 quantiles of the chi-square: p=2 -> 13.8 ; p=10 -> 29.6
normal orders above the theoretical threshold: 2.3 % (theory: 0.1%); frauds above it: 54.1 %
```

**Masking, again.** The mean $\mu$ and the covariance $\Sigma$ are **estimated on the data**, and therefore distorted by the anomalies themselves. When anomalies are numerous or clustered, they inflate $\Sigma$ and their distances shrink. The **minimum covariance determinant** estimator (MCD) computes $\mu$ and $\Sigma$ on the subset of $h\approx90\%$ of the points whose covariance has the smallest determinant: the points that stretch the cloud are left out. The figure shows the effect on a simulated example where 20% of the points form a distant group.

```python hide
rng_m = np.random.default_rng(5)
normals = rng_m.multivariate_normal([0, 0], [[1, 0.8], [0.8, 1]], 800)
contaminated = rng_m.multivariate_normal([4.5, -2.5], [[0.25, 0], [0, 0.25]], 200)
data_m = np.vstack([normals, contaminated])
classical_m = np.cov(data_m.T); center_c = data_m.mean(axis=0)
mcd_m = MinCovDet(random_state=0, support_fraction=0.8).fit(data_m)
def ellipse(center, cov, level):
    angles = np.linspace(0, 2 * np.pi, 200); L = np.linalg.cholesky(cov)
    return center[:, None] + np.sqrt(chi2.ppf(level, 2)) * L @ np.vstack([np.cos(angles), np.sin(angles)])
d2_c = np.einsum("ij,jk,ik->i", data_m - center_c, np.linalg.inv(classical_m), data_m - center_c)
d2_r = mcd_m.mahalanobis(data_m)
threshold2 = chi2.ppf(0.975, 2)
fig, ax = plt.subplots(figsize=(6.3, 4.4))
ax.scatter(*normals.T, s=7, color=MUTED, alpha=0.5, label="800 normal points")
ax.scatter(*contaminated.T, s=7, color=RED, alpha=0.7, label="200 contaminating points")
e1 = ellipse(center_c, classical_m, 0.975); e2 = ellipse(mcd_m.location_, mcd_m.covariance_, 0.975)
ax.plot(*e1, color=ORANGE, lw=2, label="classical ellipse (97.5%)"); ax.plot(*e2, color=BLUE, lw=2, label="robust ellipse, MCD (97.5%)")
ax.set_xlabel("variable 1"); ax.set_ylabel("variable 2"); ax.set_ylim(-5.8, 4); ax.legend(frameon=False, fontsize=8, loc="lower left")
plt.tight_layout(); plt.savefig("figures/ch06-masking.png", dpi=200, bbox_inches="tight"); plt.close()
print("contaminating points detected (above the 97.5% chi-square threshold): classical", round(100 * float((d2_c[800:] > threshold2).mean())), "%; robust", round(100 * float((d2_r[800:] > threshold2).mean())), "%")
print("normal points declared abnormal: classical", round(100 * float((d2_c[:800] > threshold2).mean()), 1), "%; robust", round(100 * float((d2_r[:800] > threshold2).mean()), 1), "%")
```
<!--output-->
```text
contaminating points detected (above the 97.5% chi-square threshold): classical 0 %; robust 100 %
normal points declared abnormal: classical 1.8 %; robust 1.5 %
```

![A simulated example: 800 correlated normal points (gray) and 200 contaminating points (red). The classical ellipse (orange), estimated on all the points, is stretched towards the contaminating points and swallows them; the robust MCD ellipse (blue) hugs the normal points and leaves the contaminating points outside.](figures/ch06-masking.png)

The classical ellipse, stretched by the contaminating points, **swallows them**: **none** of them (0%) exceeds the threshold, against 100% with the robust estimator. On our transactions, however, frauds make up only 0.8% of the data: there is no masking to fear, and the robust estimator does not add much (average precision of 0.410 against 0.382 for the classical version, with a much longer computing time). **Robustness has a cost, which is worth paying only if the contamination justifies it**: the more numerous or clustered the anomalies are in the training data, the more necessary it becomes.

```python hide
t0 = time.time()
mcd = MinCovDet(random_state=0, support_fraction=0.9).fit(Z_train[:15000])
evaluate("Robust Mahalanobis (MCD)", mcd.mahalanobis(Z_test))
print(table(["Mahalanobis", "Robust Mahalanobis (MCD)"]).to_string())
```
<!--output-->
```text
                            AUC     AP  precision at k  recall type 1  recall type 2
Mahalanobis               0.946  0.382           0.356          0.198          0.615
Robust Mahalanobis (MCD)  0.949  0.410           0.404          0.235          0.677
```

### 6.2.3 The nearest neighbors

The Mahalanobis distance assumes a single cloud with an elliptical shape. Real data often have several groups, curved shapes, empty areas. The idea of the **nearest neighbors** frees itself from any shape: *an order is suspicious if its neighbors are far away*. For each order, we compute the **average distance to its $k$ nearest neighbors** in a reference sample of orders (assumed to be mostly normal); the larger it is, the more isolated the order.

The number of neighbors $k$ is a **setting**. With $k=1$, a single close neighbor is enough to "clear" an order, and the score is noisy; with a very large $k$, we compare the order with the whole mass of orders, and lose the fine detail. We choose it **on the validation set** (never on the test set), among 1, 3, 5, 10, 30, and 100:

```python hide-code
grid_knn = [1, 3, 5, 10, 30, 100]
neighbors_100 = NearestNeighbors(n_neighbors=100).fit(Z_train[reference])
d_val, _ = neighbors_100.kneighbors(Z_val); d_test, _ = neighbors_100.kneighbors(Z_test)
ap_knn = {k: (average_precision_score(y_val, d_val[:, :k].mean(axis=1)), average_precision_score(y_test, d_test[:, :k].mean(axis=1))) for k in grid_knn}
k_knn = max(ap_knn, key=lambda k: ap_knn[k][0])
name_knn = f"Nearest neighbors (k = {k_knn})"
print("   k   validation AP   test AP")
for k, (v_, te_) in ap_knn.items():
    print(f"{k:4d}   {v_:13.3f}   {te_:7.3f}")
print("k chosen on the validation set:", k_knn)
```
<!--output-->
```text
   k   validation AP   test AP
   1           0.261     0.303
   3           0.321     0.378
   5           0.350     0.411
  10           0.382     0.444
  30           0.400     0.460
 100           0.399     0.448
k chosen on the validation set: 30
```

```python hide
db_, _ = NearestNeighbors(n_neighbors=k_knn).fit(X_train.values[reference]).kneighbors(X_test.values)
print("test AP with the raw (unstandardized) features, k =", k_knn, ":", round(average_precision_score(y_test, db_.mean(axis=1)), 3))
binary = [list(X.columns).index(c) for c in ["foreign_ip", "unknown_device"]]
Z_mixed_train, Z_mixed_test = Z_train.copy(), Z_test.copy()
Z_mixed_train[:, binary] = X_train.values[:, binary]; Z_mixed_test[:, binary] = X_test.values[:, binary]      # continuous features standardized, binary ones left as 0/1
dm_, _ = NearestNeighbors(n_neighbors=k_knn).fit(Z_mixed_train[reference]).kneighbors(Z_mixed_test)
print("test AP, continuous features standardized and binary ones as 0/1:", round(average_precision_score(y_test, dm_.mean(axis=1)), 3))
print("standard deviations of the two binary features:", X_train[["foreign_ip", "unknown_device"]].std().round(2).to_dict(), "| of the other features: from", round(float(X_train.drop(columns=["foreign_ip", "unknown_device"]).std().min()), 2), "to", round(float(X_train.drop(columns=["foreign_ip", "unknown_device"]).std().max()), 2))
```
<!--output-->
```text
test AP with the raw (unstandardized) features, k = 30 : 0.511
test AP, continuous features standardized and binary ones as 0/1: 0.513
standard deviations of the two binary features: {'foreign_ip': 0.2, 'unknown_device': 0.3} | of the other features: from 0.56 to 1.22
```

The average precision on the validation set goes from 0.261 for $k=1$ to **0.400 for $k=30$**, then levels off (0.399 for $k=100$): we keep $k=30$. The test set ranks the settings in the same way (0.303 for $k=1$, 0.460 for $k=30$), which is reassuring about the choice.

```python
from sklearn.neighbors import NearestNeighbors

neighbors = NearestNeighbors(n_neighbors=k_knn).fit(Z_train[reference])  # 10,000 reference orders, standardized features
distances, _ = neighbors.kneighbors(Z_test)
score_knn = distances.mean(axis=1)                                       # average distance to the k nearest neighbors
```

```python hide
evaluate(name_knn, score_knn)
print(table([name_knn]).to_string())
```
<!--output-->
```text
                              AUC    AP  precision at k  recall type 1  recall type 2
Nearest neighbors (k = 30)  0.959  0.46           0.432          0.259          0.692
```

A few points of method:

- **The features must be on comparable scales** (chapter 4, section 4.1): otherwise, the feature with the largest scale decides the distances on its own. Standardization is the default choice, and we apply it to all the detectors of this chapter so as to compare them on an equal footing. Yet it is not always the best choice: here our features have already been put on a logarithmic scale and have similar spreads, whereas the two binary features (foreign IP, unknown device) have a small standard deviation (0.20 and 0.30, against 0.56 to 1.22 for the others): standardizing **multiplies them by 5 and 3.3** and gives them a much greater weight in the distance. With the raw features, the average precision of the same neighbors rises to **0.511** (against 0.460); by standardizing only the continuous features and leaving the two binary ones as 0/1, we get **0.513**, which confirms the explanation. Application 6.3 of the workbook reproduces these calculations.
- **The computing cost.** Comparing each order with all the others is quadratic; we use a **reference sample** of 10,000 orders, which is enough to describe normal behavior (application 6.3 shows that the average precision goes from 0.37 with 500 reference orders to 0.46 with 2,000, then improves only slowly, up to 0.48 with 20,000). Index structures (trees, approximate neighborhood graphs) speed up the calculation when the dimension is modest.

This very simple method reaches an average precision of **0.460** on the test set, and finds **69%** of the type 2 frauds in the 180 alerts (against 26% of those of type 1). It rests on very few assumptions, and this is one of the reasons why it remains an excellent first try.

### 6.2.4 The local outlier factor (LOF)

One limitation of the distances to the neighbors: they assume that the **density is the same everywhere**. Imagine two groups of customers, one very concentrated (very regular buying habits) and the other very spread out. A point located 1.3 units from the center of the concentrated group is a **real anomaly for that group**, but its distance to its neighbors is *smaller* than that of many ordinary points of the spread-out group. A global distance drowns it.

The **LOF** (*Local Outlier Factor*) compares the density around a point with that of its neighbors. Here are the definitions, for an integer $k$:

1. the **$k$-distance** $d_k(p)$: the distance from $p$ to its $k$-th nearest neighbor; $N_k(p)$ is the set of its $k$ nearest neighbors;
2. the **reachability distance** of $p$ from $o$: $\operatorname{rd}_k(p,o)=\max\{d_k(o),\,d(p,o)\}$ (we never go below the $k$-distance of the neighbor, which smooths out the fluctuations);
3. the **local reachability density**: $\operatorname{lrd}_k(p)=\Bigl(\dfrac{1}{|N_k(p)|}\sum_{o\in N_k(p)}\operatorname{rd}_k(p,o)\Bigr)^{-1}$, the inverse of the average reachability distance;
4. the **outlier factor** $\mathrm{LOF}_k(p)=\dfrac{1}{|N_k(p)|}\sum_{o\in N_k(p)}\dfrac{\operatorname{lrd}_k(o)}{\operatorname{lrd}_k(p)}$: the ratio between the density of the neighbors and that of $p$.

A $\mathrm{LOF}$ close to **1** means that $p$ is as dense as its neighbors; a $\mathrm{LOF}$ **well above 1** means that $p$ is more isolated than its neighbors.

**Worked by hand: six points on a line**, at positions $0,\ 1,\ 3,\ 4.4,\ 6.1,\ 10$, with $k=2$. The table gives, for each point, its two neighbors, its 2-distance, its density, and its LOF (computed row by row with the formulas above, then checked with `scikit-learn`):

```python hide-code
pts = np.array([0, 1, 3, 4.4, 6.1, 10.0]); k = 2
D = np.abs(pts[:, None] - pts[None, :])
order = np.argsort(D, axis=1)
kdist = np.array([D[i, order[i, k]] for i in range(6)])
neighbors_toy = [[int(j) for j in order[i, 1:k + 1]] for i in range(6)]
lrd_toy = np.array([1 / np.mean([max(kdist[j], D[i, j]) for j in neighbors_toy[i]]) for i in range(6)])
lof_toy = np.array([np.mean([lrd_toy[j] for j in neighbors_toy[i]]) / lrd_toy[i] for i in range(6)])
lof_sk = -LocalOutlierFactor(n_neighbors=2).fit(pts.reshape(-1, 1)).negative_outlier_factor_
assert np.allclose(lof_toy, lof_sk)
print("position   neighbors (positions)   2-distance   lrd density   LOF")
for i in range(6):
    print(f"{pts[i]:7.1f}   {str([float(pts[j]) for j in neighbors_toy[i]]):21s}  {kdist[i]:8.1f}   {lrd_toy[i]:11.4f}   {lof_toy[i]:.3f}")
print("(check: same LOFs as scikit-learn)")
```
<!--output-->
```text
position   neighbors (positions)   2-distance   lrd density   LOF
    0.0   [1.0, 3.0]                  3.0        0.4000   1.176
    1.0   [0.0, 3.0]                  2.0        0.4000   1.176
    3.0   [4.4, 1.0]                  2.0        0.5405   0.733
    4.4   [3.0, 6.1]                  1.7        0.3922   1.220
    6.1   [4.4, 3.0]                  3.1        0.4167   1.119
   10.0   [6.1, 4.4]                  5.6        0.2105   1.921
(check: same LOFs as scikit-learn)
```

How to read it: the point at position **10**, isolated at the end of the line, has a LOF of **1.92**; the points in the middle of the group (3, 4.4, and 6.1) have LOFs fairly close to 1 (0.73, 1.22, and 1.12); point 3, which is well surrounded, is even denser than its neighbors (0.73).

```python hide
fig, ax = plt.subplots(figsize=(8, 2.3))
ax.axhline(0, color=MUTED, lw=0.8)
ax.scatter(pts, np.zeros(6), s=300 * lof_toy ** 2, color=BLUE, alpha=0.45, edgecolor=BLUE)
for i_, (x_, l_) in enumerate(zip(pts, lof_toy)): ax.annotate(f"{l_:.2f}", (x_, 0), xytext=(x_, 0.17 + 0.1 * (i_ % 2)), ha="center", fontsize=9.5, color="#0b0b0b")
ax.set_ylim(-0.3, 0.5); ax.set_xlim(-1, 11.5); ax.set_yticks([]); ax.set_xlabel("position (the number above each point is its LOF)")
plt.tight_layout(); plt.savefig("figures/ch06-lof-toy.png", dpi=200, bbox_inches="tight"); plt.close()
```

![Six points on a line. The area of each disk is proportional to the square of the outlier factor (LOF): the isolated point at 10 has the highest LOF (1.92).](figures/ch06-lof-toy.png)

Now for the advantage of the LOF over the distance to the neighbors, on a simulated example: a concentrated group of 200 points (standard deviation 0.25), a spread-out group of 100 points (standard deviation 1.5), and a point **added 1.3 units** from the center of the concentrated group (orange circle).

```python hide
rng_l = np.random.default_rng(3)
dense = rng_l.normal([0, 0], 0.25, (200, 2)); spread = rng_l.normal([6, 0], 1.5, (100, 2))
pts2 = np.vstack([dense, spread, [[1.3, 0.0]]]); idx_out = len(pts2) - 1
d_l, _ = NearestNeighbors(n_neighbors=11).fit(pts2).kneighbors(pts2); knn_l = d_l[:, 1:].mean(axis=1)
lof_l = -LocalOutlierFactor(n_neighbors=10).fit(pts2).negative_outlier_factor_
rank = lambda v: int(len(v) - (v < v[idx_out]).sum())
fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.7), sharex=True, sharey=True)
for a, sc_, title in [(ax[0], knn_l, f"Distance to the neighbors: rank {rank(knn_l)} of {len(pts2)}"), (ax[1], lof_l, f"LOF: rank {rank(lof_l)} of {len(pts2)}")]:
    m_ = a.scatter(pts2[:, 0], pts2[:, 1], c=sc_, cmap=style.SEQ, s=14); a.set_title(title, fontsize=10)
    a.scatter(*pts2[idx_out], s=170, facecolors="none", edgecolors=ORANGE, lw=2)
    a.set_xlabel("variable 1")
ax[0].set_ylabel("variable 2")
plt.tight_layout(); plt.savefig("figures/ch06-lof-densities.png", dpi=200, bbox_inches="tight"); plt.close()
print("added point: distance to the neighbors", round(float(knn_l[idx_out]), 2), "(rank", rank(knn_l), "); LOF", round(float(lof_l[idx_out]), 2), "(rank", rank(lof_l), "); largest distance to the neighbors in the spread-out group:", round(float(knn_l[200:300].max()), 2))
```
<!--output-->
```text
added point: distance to the neighbors 0.81 (rank 26 ); LOF 5.09 (rank 1 ); largest distance to the neighbors in the spread-out group: 4.08
```

![Two groups of different densities. The points are colored by the average distance to the neighbors (left) or by the LOF (right); the darker the color, the higher the score. The point added near the concentrated group (orange circle) is drowned among the points of the spread-out group on the left, and it is the most abnormal on the right.](figures/ch06-lof-densities.png)

According to the distance to the neighbors, the added point only comes in **26th place** out of 301: the points of the spread-out group, naturally further from one another, dominate it (the largest distance in the spread-out group exceeds 4). According to the LOF, it comes **first**, with a LOF of about 5: relative to its neighbors, it is five times less dense.

The LOF also depends on a setting $k$, and much more so than the plain neighbors. We choose it on the validation set, among 10, 30, 100, and 300:

```python hide-code
grid_lof = [10, 30, 100, 300]
ap_lof = {}
for k in grid_lof:
    model_lof = LocalOutlierFactor(n_neighbors=k, novelty=True).fit(Z_train[reference])
    ap_lof[k] = (average_precision_score(y_val, -model_lof.score_samples(Z_val)), average_precision_score(y_test, -model_lof.score_samples(Z_test)))
k_lof = max(ap_lof, key=lambda k: ap_lof[k][0])
name_lof = f"LOF (k = {k_lof})"
print("   k   validation AP   test AP")
for k, (v_, te_) in ap_lof.items():
    print(f"{k:4d}   {v_:13.3f}   {te_:7.3f}")
print("k chosen on the validation set:", k_lof)
```
<!--output-->
```text
   k   validation AP   test AP
  10           0.114     0.113
  30           0.243     0.306
 100           0.408     0.471
 300           0.433     0.492
k chosen on the validation set: 300
```

The average precision on the validation set goes from **0.114** for $k=10$ to **0.433** for $k=300$: a carelessly tuned LOF is a very poor detector, a well-tuned LOF is one of the best. The reason is that the "local" density estimated with few neighbors is very noisy; with 300 neighbors, it becomes stable. The best $k$ is at the edge of the grid: a wider grid might have done better, which we have not explored.

```python
from sklearn.neighbors import LocalOutlierFactor

lof = LocalOutlierFactor(n_neighbors=k_lof, novelty=True).fit(Z_train[reference])
score_lof = -lof.score_samples(Z_test)               # novelty=True: we score new points
```

```python hide
evaluate(name_lof, score_lof)
print(table([name_lof]).to_string())
```
<!--output-->
```text
                 AUC     AP  precision at k  recall type 1  recall type 2
LOF (k = 300)  0.944  0.492           0.493          0.519          0.492
```

On our transactions, the LOF tuned to $k=300$ reaches an average precision of **0.492** on the test set, better than the plain neighbors (0.460); it finds **52%** of the type 1 frauds and **49%** of those of type 2. The LOF spots orders that are isolated *relative to their neighborhood*, which suits frauds that depart locally from the usual habits without being extreme in absolute terms.

### 6.2.5 What these methods see, and what they miss

All the methods of this section are fitted without labels, on the same training set (or on a sample of it). The table summarizes their performance on the test set.

```python hide-code
print(table(["Classical z-score", "Robust z-score (with fallback)", "Mahalanobis", "Robust Mahalanobis (MCD)", name_knn, name_lof]).to_string())
```
<!--output-->
```text
                                  AUC     AP  precision at k  recall type 1  recall type 2
Classical z-score               0.939  0.433           0.452          0.457          0.477
Robust z-score (with fallback)  0.930  0.331           0.342          0.222          0.600
Mahalanobis                     0.946  0.382           0.356          0.198          0.615
Robust Mahalanobis (MCD)        0.949  0.410           0.404          0.235          0.677
Nearest neighbors (k = 30)      0.959  0.460           0.432          0.259          0.692
LOF (k = 300)                   0.944  0.492           0.493          0.519          0.492
```

Two lessons, which section 6.4.5 will take up again with the methods that follow:

1. **Each method defines "normal" differently**, and therefore finds different frauds. Mahalanobis and the neighbors (with 69%) mostly find type 2 and little of type 1 (from 20 to 26%); the classical z-score balances them (0.46 and 0.48); and the LOF tuned to $k=300$ finds the two types in roughly equal shares (52% and 49%). There is no "best method" in absolute terms.
2. **The tuning matters as much as the method.** The LOF goes from an average precision of 0.11 (with 10 neighbors) to 0.49 (with 300); the plain neighbors vary from 0.30 to 0.46 depending on $k$. No setting is universal, and without labels we cannot know which one is suitable: that is why we keep a **labeled validation set**, even a small one, for tuning, and a test set for judging.

> ✅ **Key takeaways.**
> - The **z-score** judges each variable on its own; the mean and the standard deviation are distorted by the anomalies (**masking**): the median and the **MAD** (constant 1.4826) are robust. Beware of the **zero MAD** (more than half of the values identical).
> - The **Mahalanobis distance** $d_M^2=(x-\mu)^\top\Sigma^{-1}(x-\mu)$ takes correlations into account; under the Gaussian assumption it follows a $\chi^2_p$. The robust version (MCD) is only useful if the contamination is substantial.
> - The **distance to the $k$ nearest neighbors** assumes no shape; it needs features on comparable scales and a $k$ **chosen on a validation set**.
> - The **LOF** compares the density of a point with that of its neighbors: it detects **local** anomalies when densities vary; it is **very sensitive to $k$** (average precision from 0.11 to 0.49 depending on the setting).
> - None of these methods is the best everywhere; each has its favorite frauds.

> 📒 **Practice.** Workbook, chapter 6: applications 6.2 and 6.3, exercises 6.5 to 6.7.
