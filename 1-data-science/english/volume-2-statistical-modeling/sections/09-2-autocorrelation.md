## 9.2 Spatial autocorrelation

> 💡 **Intuition.** The map of sales by zone (9.1) seems to be made of islands. To find out whether this impression is real, we ask a simple question: **does the value of a zone resemble the average of its neighbors?** If so, the values are *positively autocorrelated in space*. If neighboring zones are opposites (a high one surrounded by low ones), the autocorrelation is *negative*. If the neighborhood tells us nothing about the value, there is none. Moran's I turns this question into a number, and a permutation test tells us whether that number is larger than what chance would produce.

### 9.2.1 Defining "neighbor": the weight matrix

There is no "natural" notion of neighborhood: it is up to us to **choose** one, and this choice is written as a matrix $W$ of size $n\times n$, the **weight matrix** (or neighborhood matrix). Its entry $w_{ij}\ge0$ says how much zone $j$ counts as a neighbor of zone $i$, with $w_{ii}=0$ (a zone is not its own neighbor). The usual definitions:

- **Rook contiguity**: $w_{ij}=1$ if the zones share a border (a side); **queen contiguity**: if they share a border *or* a corner (on a grid: 4 neighbors versus 8).
- **$k$ nearest neighbors**: $w_{ij}=1$ if $j$ is one of the $k$ points closest to $i$. Convenient for points (addresses), but $W$ is no longer symmetric.
- **Distance band**: $w_{ij}=1$ if the distance between $i$ and $j$ does not exceed a threshold $d$.
- **Inverse distance**: $w_{ij}=1/d_{ij}^{\alpha}$, where close points weigh more.

We almost always **standardize** by row: we divide each row by its sum, so that $\sum_j w_{ij}=1$. Then $(Wz)_i$ is the **average** of the values of the neighbors of $i$, which makes the formulas readable. Let $S_0=\sum_{i,j}w_{ij}$ denote the sum of all the weights (equal to $n$ after row standardization).

Here is a tiny example that we will keep for the hand calculations: a $3\times3$ grid of nine zones numbered from 0 to 8 row by row, with rook contiguity.

```python hide
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

def rook_contiguity(n_rows, n_cols):
    """Binary matrix of neighbors that share a side (up, down, left, right)."""
    n = n_rows * n_cols
    W = np.zeros((n, n))
    for i in range(n_rows):
        for j in range(n_cols):
            for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                if 0 <= i + di < n_rows and 0 <= j + dj < n_cols:
                    W[i * n_cols + j, (i + di) * n_cols + (j + dj)] = 1
    return W

W3 = rook_contiguity(3, 3)
print(W3.astype(int))
print("number of neighbors per zone:", W3.sum(axis=1).astype(int))
print("S0 (sum of all the weights):", int(W3.sum()))
```
<!--output-->
```text
[[0 1 0 1 0 0 0 0 0]
 [1 0 1 0 1 0 0 0 0]
 [0 1 0 0 0 1 0 0 0]
 [1 0 0 0 1 0 1 0 0]
 [0 1 0 1 0 1 0 1 0]
 [0 0 1 0 1 0 0 0 1]
 [0 0 0 1 0 0 0 1 0]
 [0 0 0 0 1 0 1 0 1]
 [0 0 0 0 0 1 0 1 0]]
number of neighbors per zone: [2 3 2 3 4 3 2 3 2]
S0 (sum of all the weights): 24
```

The corners have 2 neighbors, the edges 3 and the center 4: in total, $S_0=24$ directed links, that is, 12 shared borders counted in both directions. To get the row-standardized version, we simply divide each row by its sum.

```python hide
def standardize_rows(W):
    """Row standardization: each row sums to 1 (rows of zeros are left untouched)."""
    s = W.sum(axis=1, keepdims=True)
    return np.divide(W, s, out=np.zeros_like(W), where=s > 0)

W3s = standardize_rows(W3)
print(np.round(W3s[4], 2), "<- row of the center: 1/4 for each of its 4 neighbors")
print("sum of each row:", W3s.sum(axis=1))
```
<!--output-->
```text
[0.   0.25 0.   0.25 0.   0.25 0.   0.25 0.  ] <- row of the center: 1/4 for each of its 4 neighbors
sum of each row: [1. 1. 1. 1. 1. 1. 1. 1. 1.]
```

### 9.2.2 Moran's I

Let $y_1,\dots,y_n$ be the observed values, $\bar y$ their mean and $z_i=y_i-\bar y$ the **centered** values. **Moran's I** is

$$I=\frac{n}{S_0}\;\frac{\sum_{i}\sum_{j}w_{ij}\,z_i\,z_j}{\sum_i z_i^2}.$$

Let us read it piece by piece. The numerator $\sum_{ij}w_{ij}z_iz_j$ adds up, for each pair of neighbors, the **product** of their deviations from the mean: it is positive when the two neighbors are on the same side of the mean (both high or both low) and negative when they are on opposite sides. The denominator $\sum z_i^2$ is the total variance (up to a factor), which acts as a **normalization**: $I$ resembles a correlation coefficient between a zone and its neighbors. The factor $n/S_0$ compensates for the number of links.

> 💡 **A geometric reading.** With a row-standardized matrix ($S_0=n$), $I=\dfrac{z^\top Wz}{z^\top z}$. But $Wz$ is the vector of the **averages of the neighboring values**. So $I$ is exactly the **slope of the regression line** of "the average of my neighbors" on "my value": the *Moran scatter plot* ($Wz$ against $z$) shows what the index measures. A slope of 0.6 means: when a zone is 10 above the mean, its neighbors are, on average, 6 above it.

**Worked by hand.** On the $3\times3$ grid with binary weights ($S_0=24$), take the values 1 to 9 arranged row by row: a steady progression, hence neighbors that resemble each other.

$$\begin{pmatrix}1&2&3\\4&5&6\\7&8&9\end{pmatrix},\qquad \bar y=5,\qquad z=\begin{pmatrix}-4&-3&-2\\-1&0&1\\2&3&4\end{pmatrix},\qquad \sum z_i^2=60.$$

The sum $\sum_{ij}w_{ij}z_iz_j$ counts each border twice, once in each direction. Let us compute the 12 products across the borders, grouped by the direction in which the two neighbors are lined up.

- **Horizontal neighbors**: $(-4)(-3)=12$; $(-3)(-2)=6$; $(-1)(0)=0$; $(0)(1)=0$; $(2)(3)=6$; $(3)(4)=12$: total 36.
- **Vertical neighbors**: $(-4)(-1)=4$; $(-1)(2)=-2$; $(-3)(0)=0$; $(0)(3)=0$; $(-2)(1)=-2$; $(1)(4)=4$: total 4.

The sum over the borders is 40, so $\sum_{ij}w_{ij}z_iz_j=2\times40=80$ and

$$I=\frac{9}{24}\times\frac{80}{60}=0.5 .$$

Now the opposite arrangement, a **checkerboard**: 1s and 9s that alternate, so that every zone has only neighbors very different from itself. Here $\bar y=41/9$, the zones with a 1 have $z=-32/9$, those with a 9 have $z=+40/9$, and each border links a 1 to a 9 (product $-1280/81$). There are 12 borders, so $\sum_{ij}w_{ij}z_iz_j=-2\times12\times1280/81$, and $\sum z^2=11520/81$. Working it all out, $I=\frac{9}{24}\times\frac{-30720}{11520}=-1$: an almost maximal negative autocorrelation. Let us check both calculations, then the row-standardized version.

```python
def moran(y, W):
    """Moran's I of y for the weight matrix W (standardized or not)."""
    z = np.asarray(y, dtype=float) - np.mean(y)
    return len(z) / W.sum() * (z @ W @ z) / (z @ z)

progression = np.arange(1, 10)
checkerboard = np.array([1, 9, 1, 9, 1, 9, 1, 9, 1], dtype=float)
print("progression 1..9, binary weights      :", round(moran(progression, W3), 4))
print("checkerboard,     binary weights      :", round(moran(checkerboard, W3), 4))
print("progression 1..9, standardized weights:", round(moran(progression, W3s), 4))
print("E[I] without autocorrelation, n = 9   :", round(-1 / (9 - 1), 4))
```
<!--output-->
```text
progression 1..9, binary weights      : 0.5
checkerboard,     binary weights      : -1.0
progression 1..9, standardized weights: 0.5556
E[I] without autocorrelation, n = 9   : -0.125
```

The values 0.5 and −1 match our hand calculations. The standardized version gives a slightly different number: the **choice of $W$ is part of the model**, and it must be reported with the result.

> 📐 **What is $I$ worth when there is no autocorrelation?** Under the null hypothesis "the values are exchangeable" (no relation to position), any permutation of the $y_i$ over the zones is as plausible as any other. For $i\ne j$, $\mathbb E[z_iz_j]=\frac{1}{n(n-1)}\sum_{a\ne b}z_az_b=\frac{(\sum_a z_a)^2-\sum_a z_a^2}{n(n-1)}=-\frac{\sum_a z_a^2}{n(n-1)}$, because $\sum_a z_a=0$. Since $w_{ii}=0$, it follows that
>
> $$\mathbb E[I]=\frac{n}{S_0}\,\frac{\sum_{i\ne j}w_{ij}\,\mathbb E[z_iz_j]}{\sum z_i^2}=\frac{n}{S_0}\cdot S_0\cdot\frac{-1}{n(n-1)}=-\frac{1}{n-1}.$$
>
> This is not exactly 0 (the constraint "the mean of the $z$ is zero" induces a very slight negative correlation), but for $n=144$ zones, $-1/143\approx-0.007$: negligible. For $n=9$, the expected value is $-0.125$, which is far from negligible: we do **not compare** a small Moran's I to zero but to $-1/(n-1)$.

**Making sense of the observed value: two routes.** What value of $I$ counts as "large"? We need to know the distribution of $I$ under the null hypothesis.

1. **Normal approximation.** If we assume that the $y_i$ are normal, the variance of $I$ is known:
$$\operatorname{Var}(I)=\frac{n^2S_1-nS_2+3S_0^2}{(n^2-1)S_0^2}-\mathbb E[I]^2,$$
with $S_1=\frac12\sum_{ij}(w_{ij}+w_{ji})^2$ and $S_2=\sum_i\big(\sum_j w_{ij}+\sum_j w_{ji}\big)^2$. We then form $z_I=(I-\mathbb E[I])/\sqrt{\operatorname{Var}(I)}$ and compare it to a standard normal distribution.
2. **Permutations.** Simpler, and with no assumption about the distribution: we **shuffle** the values over the zones $B$ times, recompute $I$ each time, and see where the observed value falls among these $B$ values. This is the *permutation test* of volume I (section 3.7.4), applied to space. The one-sided p-value for positive autocorrelation is $\dfrac{1+\#\{I^*\ge I_{\text{obs}}\}}{B+1}$.

Let us apply them to our 144 zones, with queen contiguity (8 neighbors). The sales were produced by a **spatial autoregressive model** (SAR): we start from independent noise $e_i$ and propagate it through space with $z=(I-\rho W)^{-1}e$ (here $I$ is the identity matrix), so that each zone is a reflection of its neighbors, with strength $\rho=0.9$ (the generator is in `build/data_ch09.py`, and the workbook rebuilds it step by step in application 9.2).

```python hide
def queen_contiguity(n_rows, n_cols):
    """Neighbors that share a side or a corner (8 directions)."""
    n = n_rows * n_cols
    W = np.zeros((n, n))
    for i in range(n_rows):
        for j in range(n_cols):
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    if (di, dj) != (0, 0) and 0 <= i + di < n_rows and 0 <= j + dj < n_cols:
                        W[i * n_cols + j, (i + di) * n_cols + (j + dj)] = 1
    return W

def zone_grid(seed=9, n_rows=12, n_cols=12, rho=0.9):
    rng = np.random.default_rng(seed)
    W = standardize_rows(queen_contiguity(n_rows, n_cols))
    n = n_rows * n_cols
    e = rng.normal(size=n)
    z = np.linalg.solve(np.eye(n) - rho * W, e)               # z = (I - rho W)^-1 e
    pop = np.round(rng.lognormal(8.5, 0.5, n)).astype(int)
    row, col = np.divmod(np.arange(n), n_cols)
    return pd.DataFrame({"id": np.arange(n), "row": row, "col": col, "x": col * 5.0 + 2.5, "y": row * 5.0 + 2.5,
                         "population": pop, "sales_per_capita": np.round(50 + 8 * z, 2),
                         "sales_noise": np.round(rng.normal(50, 8, n), 2)})

zones = zone_grid()
file = pd.read_csv("data/ch09-zones.csv")
print("identical to the file provided:", np.allclose(zones[["sales_per_capita", "sales_noise"]], file[["sales_per_capita", "sales_noise"]]))
print(zones[["sales_per_capita", "sales_noise"]].describe().round(2).to_string())
```
<!--output-->
```text
identical to the file provided: True
       sales_per_capita  sales_noise
count            144.00       144.00
mean              52.89        50.22
std               13.51         8.15
min               19.29        29.97
25%               44.29        43.90
50%               53.43        50.36
75%               62.67        56.50
max               81.49        71.64
```

We have two variables: `sales_per_capita` (structured in space) and `sales_noise` (independent noise, with **no** spatial structure; its mean and standard deviation are of the same order as those of the other variable, without being identical). This second variable is our *control*: a good index should see only chance in it.

```python hide-code
W = standardize_rows(queen_contiguity(12, 12))
n = len(zones)

def weight_sums(W):
    S0 = W.sum()
    S1 = 0.5 * ((W + W.T) ** 2).sum()
    S2 = ((W.sum(axis=1) + W.sum(axis=0)) ** 2).sum()
    return S0, S1, S2

def moran_normal(y, W):
    """I, E[I], standard deviation under normality and z_I."""
    n = len(y)
    S0, S1, S2 = weight_sums(W)
    E = -1 / (n - 1)
    var = (n**2 * S1 - n * S2 + 3 * S0**2) / ((n**2 - 1) * S0**2) - E**2
    I = moran(y, W)
    return I, E, np.sqrt(var), (I - E) / np.sqrt(var)

def moran_permutations(y, W, B=9999, seed=1):
    """B values of I obtained by shuffling y over the zones."""
    rng = np.random.default_rng(seed)
    z = np.asarray(y, dtype=float) - np.mean(y)
    idx = np.argsort(rng.random((B, len(z))), axis=1)          # B permutations of 0..n-1
    Z = z[idx]                                                  # each row is a shuffle of z
    return len(z) / W.sum() * (((Z @ W) * Z).sum(axis=1)) / (z @ z)

rows = []
for name in ["sales_per_capita", "sales_noise"]:
    y = zones[name].to_numpy()
    I, E, sd, zI = moran_normal(y, W)
    sim = moran_permutations(y, W)
    p_perm = (1 + (sim >= I).sum()) / (len(sim) + 1)
    rows.append({"variable": name, "I": I, "E[I]": E, "std_dev": sd, "z": zI, "p_normal": stats.norm.sf(zI),
                 "p_permutation": p_perm, "sd_perm": sim.std()})
res = pd.DataFrame(rows)
with pd.option_context("display.float_format", "{:.4g}".format, "display.width", 150):
    print(res.to_string(index=False))
```
<!--output-->
```text
        variable       I      E[I]  std_dev       z  p_normal  p_permutation  sd_perm
sales_per_capita  0.6207 -0.006993  0.04429   14.17 6.802e-46         0.0001  0.04468
     sales_noise -0.0214 -0.006993  0.04429 -0.3253    0.6275         0.6132  0.04445
```

The structured variable has a clearly positive Moran's I and a p-value equal to the smallest one we can get with $B=9999$ permutations (never 0: the $+1$ in the numerator stands for the observed value itself). The control, on the other hand, is close to $-1/(n-1)$ and its p-value is high. Notice too that the standard deviation obtained by permutations is close to that of the normal formula: two routes, one conclusion.

> ⚠️ **Moran's I is not $\rho$.** We produced the data with $\rho=0.9$, yet $I\ne0.9$. The parameter $\rho$ of a SAR model and Moran's I measure dependence **on different scales**: $\rho$ governs how a shock spreads from one zone to the next, whereas $I$ summarizes the average resemblance between **direct** neighbors. Strong propagation ($\rho$ close to 1) produces large patches, but the resemblance between two immediate neighbors remains partial. Never compare $I$ to a probability or to a coefficient of the model.

The **Moran scatter plot** (the average of the neighbors against the value of the zone) and the histogram of the null distribution show more clearly what $I$ measures:

```python hide
BLUE, ORANGE, AQUA, RED = "#2a78d6", "#eb6834", "#1baf7a", "#e34948"
y = zones["sales_per_capita"].to_numpy()
zc = y - y.mean()
lag = W @ zc
I_obs = moran(y, W)
sim = moran_permutations(y, W)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.4))
ax1.scatter(zc, lag, s=16, color=BLUE, alpha=0.7)
slope, intercept = np.polyfit(zc, lag, 1)
xs = np.array([zc.min(), zc.max()])
ax1.plot(xs, slope * xs + intercept, color=ORANGE, lw=2)
ax1.axhline(0, color="#999999", lw=0.8); ax1.axvline(0, color="#999999", lw=0.8)
ax1.set_xlabel("deviation of the zone from the mean  z"); ax1.set_ylabel("average deviation of its neighbors  W z")
ax1.set_title(f"Moran scatter plot (slope = I = {slope:.3f})")

ax2.hist(sim, bins=50, color="#b9d0f0", edgecolor="white")
ax2.axvline(I_obs, color=ORANGE, lw=2)
ax2.annotate(f"observed I = {I_obs:.3f}", (I_obs, 400), xytext=(-8, 0), textcoords="offset points", ha="right", color=ORANGE)
ax2.set_xlabel("I after shuffling the values (9999 permutations)"); ax2.set_ylabel("count")
ax2.set_title("What chance would produce")
plt.tight_layout()
plt.savefig("figures/ch09-moran.png", dpi=200, bbox_inches="tight")
print("slope of the scatter plot:", round(slope, 4), "| I:", round(I_obs, 4), "| identical:", np.isclose(slope, I_obs))
```
<!--output-->
```text
slope of the scatter plot: 0.6207 | I: 0.6207 | identical: True
```

![Left: Moran scatter plot of sales per capita; the slope of the line is Moran's I. Right: distribution of I when the values are shuffled at random over the zones (null hypothesis), and the observed value.](figures/ch09-moran.png)

The slope of the scatter plot is **equal** to Moran's I, as announced. The histogram on the right shows the distribution of $I$ when the values are assigned at random: centered on a number close to zero, with a spread of about 0.05. The observed value is far to the right of this distribution: chance does not produce such an alignment.

**Sensitivity to the choice of $W$.** Does the result depend on our definition of the neighborhood? Let us recompute $I$ with five definitions, built from the **distances** between the centers of the zones, which is how one proceeds with arbitrary points in space.

```python hide-code
xy = zones[["x", "y"]].to_numpy()
Dd = np.sqrt(((xy[:, None, :] - xy[None, :, :]) ** 2).sum(axis=2))      # Euclidean distances (km)

def band_weights(D, d):
    W = ((D > 0) & (D <= d)).astype(float)
    return W

def knn_weights(D, k):
    W = np.zeros_like(D)
    for i in range(len(D)):
        neighbors = np.argsort(D[i])[1:k + 1]                       # skip the zero distance (the zone itself)
        W[i, neighbors] = 1
    return W

variants = {
    "rook (distance <= 5 km)": band_weights(Dd, 5.0),
    "queen (distance <= 7.1 km)": band_weights(Dd, 7.1),
    "10 km band": band_weights(Dd, 10.0),
    "4 nearest neighbors": knn_weights(Dd, 4),
    "8 nearest neighbors": knn_weights(Dd, 8),
}
rows = []
for name, Wv in variants.items():
    Ws = standardize_rows(Wv)
    sim_v = moran_permutations(y, Ws, B=999, seed=3)
    I_v = moran(y, Ws)
    rows.append({"definition": name, "mean_neighbors": Wv.sum(axis=1).mean(), "I": I_v,
                 "I_control": moran(zones["sales_noise"].to_numpy(), Ws),
                 "p_permutation": (1 + (sim_v >= I_v).sum()) / 1000})
with pd.option_context("display.float_format", "{:.3f}".format, "display.width", 150):
    print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
                definition  mean_neighbors     I  I_control  p_permutation
   rook (distance <= 5 km)           3.667 0.627     -0.034          0.001
queen (distance <= 7.1 km)           7.028 0.621     -0.021          0.001
                10 km band          10.361 0.572      0.009          0.001
       4 nearest neighbors           4.000 0.618     -0.013          0.001
       8 nearest neighbors           8.000 0.607      0.011          0.001
```

All the choices give a clearly positive index and the smallest possible p-value, and the control stays close to zero. But **the value of $I$ changes**: the wider the neighborhood, the more we mix zones that have little in common, and the lower the index. The rule to remember: a conclusion such as "there is autocorrelation" should not depend on the choice of $W$, whereas the **value** of $I$ only makes sense for a given $W$. So we always report the definition we chose.

### 9.2.3 Geary's C

Moran's I compares each zone **with the mean** (through the deviations $z_i$). Geary's C compares neighboring zones directly **with each other**:

$$C=\frac{n-1}{2S_0}\;\frac{\sum_{i}\sum_{j}w_{ij}\,(y_i-y_j)^2}{\sum_i z_i^2}.$$

The numerator is the sum of the squared **differences** between neighbors, which will be small if neighbors resemble each other. Without autocorrelation, $\mathbb E[C]=1$. A value **below 1** indicates positive autocorrelation; above 1, negative autocorrelation. The scale is therefore reversed compared with Moran. Geary's C is more sensitive to **local differences** (at the scale of a pair of neighbors), while Moran's I, which goes through the global mean, is more sensitive to the overall structure.

> 📐 **The link with the variogram (9.3).** The term $\frac12(y_i-y_j)^2$ is exactly the *semivariance* of a pair, the building block of the variogram. Geary's C is therefore, up to a normalization, an average of semivariances **over neighboring pairs** divided by the total variance. It is a first approximation of the variogram at a single distance.

```python hide-code
def geary(y, W):
    y = np.asarray(y, dtype=float)
    z = y - y.mean()
    diff2 = (y[:, None] - y[None, :]) ** 2
    return (len(y) - 1) * (W * diff2).sum() / (2 * W.sum() * (z @ z))

def geary_permutations(y, W, B=999, seed=4):
    rng = np.random.default_rng(seed)
    return np.array([geary(rng.permutation(y), W) for _ in range(B)])

rows = []
for name in ["sales_per_capita", "sales_noise"]:
    yy = zones[name].to_numpy()
    C = geary(yy, W)
    sim_c = geary_permutations(yy, W)
    rows.append({"variable": name, "C": C, "mean_perm": sim_c.mean(), "p_perm (small C)": (1 + (sim_c <= C).sum()) / (len(sim_c) + 1)})
with pd.option_context("display.float_format", "{:.4f}".format, "display.width", 150):
    print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
        variable      C  mean_perm  p_perm (small C)
sales_per_capita 0.3950     1.0033            0.0010
     sales_noise 0.9909     0.9997            0.4030
```

The two indices tell the same story: the structured variable has a $C$ well below 1, and the control is close to 1.

### 9.2.4 Where are the islands? Local indicators (LISA)

A single number for the whole map does not say **where** the islands are. **Local indicators of spatial association** (LISA) break Moran's I down into one contribution per zone:

$$I_i=\frac{z_i}{m_2}\sum_j w_{ij}\,z_j,\qquad m_2=\frac1n\sum_k z_k^2 .$$

With a row-standardized matrix, the sum of the $I_i$ is exactly $n\,I$. Each $I_i$ is positive when zone $i$ and its neighbors are on the same side of the mean. The sign of $z_i$ and that of the neighbors' average $(Wz)_i$ give the **four quadrants** of the Moran scatter plot:

- **HH**: a high zone surrounded by high zones (an **island of high values**);
- **LL**: a low zone surrounded by low zones (an island of low values);
- **HL / LH**: a high zone surrounded by low ones (or the reverse), which are local **outliers**.

To find out whether an $I_i$ is significant, we use a **conditional permutation**: we keep the value of zone $i$ fixed, shuffle the other values over the other zones, and recompute $I_i$. But beware: we are running **144 tests at once**. As in volume I (section 3.5.5), without a correction we would expect about 7 false positives (5% of 144) even on data with no structure; we will use the **Benjamini–Hochberg** procedure.

```python hide-code
def lisa(y, W, B=999, seed=2):
    """Local Moran, quadrant, and two-sided p-value by conditional permutation."""
    rng = np.random.default_rng(seed)
    y = np.asarray(y, dtype=float)
    n = len(y)
    z = y - y.mean()
    m2 = (z @ z) / n
    lag = W @ z
    Ii = z * lag / m2
    pv = np.empty(n)
    for i in range(n):
        neighbors = np.flatnonzero(W[i])
        weights = W[i, neighbors]
        r = rng.random((B, n))
        r[:, i] = 2.0                                           # excludes zone i from the draw
        drawn = np.argsort(r, axis=1)[:, :len(neighbors)]       # values drawn for the neighbors
        sim = z[i] * (z[drawn] * weights).sum(axis=1) / m2
        p_high = (1 + (sim >= Ii[i]).sum()) / (B + 1)
        p_low = (1 + (sim <= Ii[i]).sum()) / (B + 1)
        pv[i] = min(1.0, 2 * min(p_high, p_low))
    quadrant = np.where(z > 0, np.where(lag > 0, "HH", "HL"), np.where(lag > 0, "LH", "LL"))
    return Ii, quadrant, pv

def benjamini_hochberg(p, alpha=0.05):
    """Returns a boolean array of the rejected hypotheses (FDR controlled at alpha)."""
    p = np.asarray(p)
    m = len(p)
    order = np.argsort(p)
    ok = p[order] <= (np.arange(1, m + 1) / m) * alpha
    rejected = np.zeros(m, dtype=bool)
    if ok.any():
        rejected[order[: np.max(np.flatnonzero(ok)) + 1]] = True
    return rejected

rows = []
results = {}
for name in ["sales_per_capita", "sales_noise"]:
    Ii, quad, pv = lisa(zones[name].to_numpy(), W)
    rej = benjamini_hochberg(pv)
    results[name] = (Ii, quad, pv, rej)
    counts = pd.Series(np.where(rej, quad, "not significant")).value_counts()
    rows.append({"variable": name, "sum_Ii/n": Ii.sum() / len(Ii), "I_global": moran(zones[name].to_numpy(), W),
                 "raw p<0.05": int((pv < 0.05).sum()), "significant (BH)": int(rej.sum()),
                 "HH": int(counts.get("HH", 0)), "LL": int(counts.get("LL", 0)),
                 "HL": int(counts.get("HL", 0)), "LH": int(counts.get("LH", 0))})
with pd.option_context("display.float_format", "{:.4f}".format, "display.width", 170):
    print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
        variable  sum_Ii/n  I_global  raw p<0.05  significant (BH)  HH  LL  HL  LH
sales_per_capita    0.6207    0.6207          49                35  11  22   0   2
     sales_noise   -0.0214   -0.0214           5                 0   0   0   0   0
```

The first column checks the property stated above: the mean of the $I_i$ is indeed the global Moran's I. On the control, 5 zones out of 144 (3%, roughly the 5% expected by chance) stand out with the raw p-value: this is the price of multiple testing. The Benjamini–Hochberg correction removes **all** of them (0 significant zones). On the structured variable, 49 zones are significant before correction and 35 after: 11 zones in islands of high values (HH), 22 in islands of low values (LL) and 2 outliers (LH). Let us look at the map of the significant zones.

```python hide
colors = {"HH": RED, "LL": BLUE, "HL": ORANGE, "LH": AQUA, "ns": "#e8e6df"}
fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.8))
for ax, name in zip(axes, ["sales_per_capita", "sales_noise"]):
    Ii, quad, pv, rej = results[name]
    cat = np.where(rej, quad, "ns").reshape(12, 12)
    for i in range(12):
        for j in range(12):
            ax.add_patch(plt.Rectangle((j * 5, i * 5), 5, 5, facecolor=colors[cat[i, j]], edgecolor="white", linewidth=0.8))
    ax.set_xlim(0, 60); ax.set_ylim(0, 60); ax.set_aspect("equal")
    ax.set_title("sales per capita (structured)" if name == "sales_per_capita" else "control (noise without structure)", fontsize=10)
    ax.set_xlabel("x (km)")
axes[0].set_ylabel("y (km)")
handles = [plt.Rectangle((0, 0), 1, 1, facecolor=colors[k]) for k in ["HH", "LL", "HL", "LH", "ns"]]
fig.legend(handles, ["HH: high surrounded by high", "LL: low surrounded by low", "HL: high surrounded by low", "LH: low surrounded by high", "not significant"],
           loc="lower center", ncol=5, frameon=False, fontsize=8)
plt.tight_layout(rect=(0, 0.07, 1, 1))
plt.savefig("figures/ch09-lisa.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Map of the significant local Moran indicators (Benjamini–Hochberg at 5%). Left, sales per capita: islands of high (red) and low (blue) values. Right, the control without spatial structure: no zone is significant.](figures/ch09-lisa.png)

The map on the left **locates** the islands: the global index said *that there are some*, the local indicators say *where*. On the right, the control map is empty.

> ⚠️ **Two precautions.** (1) The local indicators are **not independent** (neighboring zones share neighbors), so the actual rate of false positives is poorly controlled even with the Benjamini–Hochberg correction: treat the flagged zones as **leads to investigate**, not as discoveries. (2) Zones **on the edge** of the map have fewer neighbors: their indicators are noisier (we measure this in the workbook, exercise 9.8).

### 9.2.5 Why it matters: the regression that sees relationships that do not exist

Back to the warning of 9.1.1: autocorrelation makes the usual standard errors **too small**. Let us measure this. We simulate **two variables with no link whatsoever** (two independent SAR spatial fields, with the same strength $\rho=0.9$ as above), regress one on the other by ordinary least squares and test the slope at the 5% level. If the method is honest, we should wrongly reject in about **5%** of cases. We repeat this 1,000 times.

```python hide-code
from scipy import stats

A = np.linalg.inv(np.eye(n) - 0.9 * W)                         # (I - rho W)^-1, rho = 0.9
rng = np.random.default_rng(5)
reps = 1000
Y = A @ rng.normal(size=(n, reps))                             # 1000 "y" fields, independent of one another
X = A @ rng.normal(size=(n, reps))                             # 1000 "x" fields, independent of y

# Vectorized OLS: slope and Student test on the slope, for each of the 1000 pairs
xc, yc = X - X.mean(axis=0), Y - Y.mean(axis=0)
b = (xc * yc).sum(axis=0) / (xc ** 2).sum(axis=0)
res = yc - b * xc
s2 = (res ** 2).sum(axis=0) / (n - 2)
t = b / np.sqrt(s2 / (xc ** 2).sum(axis=0))
p_ols = 2 * stats.t.sf(np.abs(t), n - 2)
print("OLS: proportion of rejections at 5% although there is NO link:", round((p_ols < 0.05).mean(), 3))

# "Effective" number of independent observations for estimating a mean
var_y = Y.var()                                                # variance of one zone
var_mean = Y.mean(axis=0).var()                                # variance of the mean of the 144 zones
print("variance of one zone:", round(var_y, 2), "| variance of the mean of 144 zones:", round(var_mean, 3),
      "| if independent, it would be", round(var_y / n, 3))
print("effective number of independent observations:", round(var_y / var_mean, 1), "out of", n)
```
<!--output-->
```text
OLS: proportion of rejections at 5% although there is NO link: 0.459
variance of one zone: 3.9 | variance of the mean of 144 zones: 0.706 | if independent, it would be 0.027
effective number of independent observations: 5.5 out of 144
```

The result is unequivocal: instead of the promised 5%, the usual test wrongly rejects in **46%** of cases, almost one time in two. And for estimating a mean, our 144 zones are worth about **5.5 independent observations**: the variance of the mean is 0.71, versus 0.027 if the zones were independent. The usual test assumes independent errors; here they are not, and the standard error of the slope is underestimated by a large factor.

> 💡 **The remedy, in principle.** The dependence must be taken into account in the calculation. If we **knew** the covariance structure $\Sigma$ of the errors, we would apply **generalized least squares** (GLS), that is, least squares on *whitened* data. For our SAR model, the whitening is explicit: multiplying the vector $y$ by $(I-\rho W)$ "undoes" the propagation. Let us check that this restores the level of the test, assuming here that $\rho$ is known (the ideal case; in practice we estimate it).

```python hide-code
T = np.eye(n) - 0.9 * W                                        # whitening operator (rho known)
ones = np.ones(n)
rejections = 0
for r in range(reps):
    ys = T @ Y[:, r]
    Xs = np.column_stack([T @ ones, T @ X[:, r]])             # constant and x, whitened
    coef, *_ = np.linalg.lstsq(Xs, ys, rcond=None)
    resid = ys - Xs @ coef
    s2 = resid @ resid / (n - 2)
    cov = s2 * np.linalg.inv(Xs.T @ Xs)
    tt = coef[1] / np.sqrt(cov[1, 1])
    rejections += 2 * stats.t.sf(abs(tt), n - 2) < 0.05
print("GLS with known rho: proportion of rejections at 5%:", rejections / reps)

# And within a single pair (the first one): the OLS residuals reveal the problem
Xd = np.column_stack([np.ones(n), X[:, 0]])
beta = np.linalg.lstsq(Xd, Y[:, 0], rcond=None)[0]
residuals = Y[:, 0] - Xd @ beta
sim_r = moran_permutations(residuals, W, B=999, seed=6)
print("Moran's I of the OLS residuals (first pair):", round(moran(residuals, W), 3),
      "| permutation p-value:", round((1 + (sim_r >= moran(residuals, W)).sum()) / 1000, 3))
```
<!--output-->
```text
GLS with known rho: proportion of rejections at 5%: 0.053
Moran's I of the OLS residuals (first pair): 0.425 | permutation p-value: 0.001
```

With generalized least squares, the level of the test falls back to 5.3%, very close to the nominal 5%. And, as the last line shows, there is a simple **warning signal** for a real analysis: compute Moran's I on the **residuals** of the model. If it is significant, the errors are not independent and the usual standard errors should be discarded.

> 💡 **In practice.** We do not know $\rho$: we estimate it with a **spatial autoregressive model** (the *spatial lag* or the *spatial error model*, estimated by maximum likelihood), or we model the covariance with a variogram (section 9.3, universal kriging), or we use **standard errors that are robust by spatial blocks**. The exact tools are beyond the scope of this chapter, but the message is general: *if your observations are close together in space, test the autocorrelation of the residuals before reading your p-values.*

> ✅ **Key takeaways.**
> - To talk about autocorrelation, you must **define the neighborhood**: a weight matrix $W$ (contiguity, $k$ neighbors, distance band), almost always row-standardized. This choice is part of the result.
> - **Moran's I**: $I=\frac{n}{S_0}\frac{\sum w_{ij}z_iz_j}{\sum z_i^2}$. With a standardized $W$, it is the slope of "average of the neighbors" against "value of the zone". Under the null hypothesis, $\mathbb E[I]=-1/(n-1)$; we test it by **permutations**.
> - **Geary's C** ($\mathbb E[C]=1$, $C<1$ for positive autocorrelation) is more sensitive to local differences.
> - **Local indicators** (LISA) say *where* the islands (HH, LL) and the outliers (HL, LH) are; with 144 tests, you must **correct** (Benjamini–Hochberg).
> - Ignoring autocorrelation leads you to **reject wrongly** far more often than 5% of the time: test Moran's I on the residuals before believing a p-value.

> 📒 **Practice.** Workbook, chapter 9: applications 9.2 and 9.3, exercises 9.3, 9.4, 9.7, 9.8 and 9.9.
