## 9.4 Point processes

> 💡 **Intuition.** So far, the locations were given (the 144 zones, the delivery addresses chosen by the customers) and it was the **value** that was random. Now the **positions** themselves are the phenomenon: where do the shop's customers live? Are they scattered at random, **clustered** in neighborhoods (an ad, word of mouth), or surprisingly **well spaced** (each one choosing an address away from the others)? To answer, we compare what we observe with what **complete randomness** would produce.

### 9.4.1 Complete randomness: the spatial Poisson process

To recognize a departure from randomness, we must first define randomness. A point pattern shows **complete spatial randomness** (CSR) when it is a **homogeneous Poisson process** with intensity $\lambda$ (the average number of points per km²):

1. the number of points in a region $B$ follows a Poisson distribution with mean $\lambda\,|B|$, where $|B|$ is the area of the region;
2. the numbers of points in **disjoint** regions are independent;
3. given the total number of points $n$ in the window, the points are **independent and uniform** over the window.

Property 3 is the most useful in practice: producing a random pattern on a window means drawing $n$ uniform points. CSR is our **null hypothesis**: no attraction or repulsion between points, and the same density everywhere. The two typical departures are **clustering** (points gathered in groups) and **regularity** (points that repel each other, with a minimum distance between them).

Let us produce three patterns in the same $10\times10$ km window (100 km²) around the shop, with 75 to 100 customer addresses each (the number of points in the clustered one is itself random):

- a **random** pattern (CSR) of 100 uniform points;
- a **clustered** pattern, from a **Thomas** process: "centers" (neighborhoods, followers of the same influencer) fall at random, then each center generates a Poisson number of customers, spread around it according to a normal distribution;
- a **regular** pattern, by **sequential inhibition**: we draw uniform points one after another, rejecting those that would fall less than $0.7$ km from a point already accepted.

```python hide
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

SIDE = 10.0                                  # square window, 10 km on a side
AREA = SIDE ** 2                             # 100 km²

def distances(P, Q=None):
    Q = P if Q is None else Q
    return np.sqrt(((P[:, None, :] - Q[None, :, :]) ** 2).sum(axis=2))

def poisson_pattern(n, rng):
    """CSR given n: n independent, uniform points."""
    return rng.uniform(0, SIDE, size=(n, 2))

def inhibition_pattern(n, rmin, rng):
    """Simple sequential inhibition: uniform points rejected if they are less than rmin from an accepted point."""
    pts = []
    while len(pts) < n:
        p = rng.uniform(0, SIDE, size=2)
        if not pts or (np.hypot(*(np.array(pts) - p).T) >= rmin).all():
            pts.append(p)
    return np.array(pts)
```

The generator of the Thomas process shows the clustering mechanism well; the other two, which are simpler, are rebuilt in the workbook (application 9.6).

```python
def thomas_pattern(kappa, mu, sigma, rng):
    """Thomas clusters: Poisson centers (density kappa), mu offspring on average, spread sigma."""
    margin = 3 * sigma                                           # centers are also generated outside the window
    n_centers = rng.poisson(kappa * (SIDE + 2 * margin) ** 2)
    centers = rng.uniform(-margin, SIDE + margin, size=(n_centers, 2))
    nb = rng.poisson(mu, size=n_centers)
    pts = np.repeat(centers, nb, axis=0) + rng.normal(0, sigma, size=(nb.sum(), 2))
    return pts[((pts >= 0) & (pts <= SIDE)).all(axis=1)]         # keep only what falls inside the window
```

We then draw the three patterns (fixed seed) and plot them:

```python hide-code
rng = np.random.default_rng(2025)
patterns = {
    "random (CSR)": poisson_pattern(100, rng),
    "clustered (Thomas)": thomas_pattern(kappa=0.08, mu=12, sigma=0.4, rng=rng),
    "regular (inhibition)": inhibition_pattern(100, 0.7, rng),
}
for name, pts in patterns.items():
    print(f"{name:24s} n = {len(pts):3d} points  (estimated intensity {len(pts) / AREA:.2f} per km²)")

BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"
fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.3))
for ax, (name, pts), color in zip(axes, patterns.items(), [BLUE, ORANGE, AQUA]):
    ax.scatter(pts[:, 0], pts[:, 1], s=16, color=color, edgecolor="white", linewidth=0.4)
    ax.set_xlim(0, SIDE); ax.set_ylim(0, SIDE); ax.set_aspect("equal")
    ax.set_title(f"{name}: {len(pts)} addresses", fontsize=10)
    ax.set_xlabel("x (km)")
axes[0].set_ylabel("y (km)")
plt.tight_layout()
plt.savefig("figures/ch09-point-patterns.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
random (CSR)             n = 100 points  (estimated intensity 1.00 per km²)
clustered (Thomas)       n =  75 points  (estimated intensity 0.75 per km²)
regular (inhibition)     n = 100 points  (estimated intensity 1.00 per km²)
figure saved
```

![Three point patterns in a 10 km × 10 km window: complete randomness (left), Thomas clusters (center), regular by inhibition (right).](figures/ch09-point-patterns.png)

The differences are visible to the naked eye: clumps and gaps in the center, very even spacing on the right, and, under complete randomness on the left, a surprising mixture of small groups and gaps: **random does not mean regular**. This is a classic pitfall: we tend to see clustering in a perfectly random pattern, because points that happen to fall close together catch the eye. Hence the need for tests.

### 9.4.2 The quadrat test

The simplest method: divide the window into $m$ equal cells and **count** the points in each cell. Under CSR, given the number $n$ of points, the counts follow a multinomial distribution with equal probabilities: each cell has the same mean $\bar c=n/m$, and we expect a variance close to the mean (a property of the Poisson distribution). We form the Pearson statistic

$$\chi^2=\sum_{k=1}^m\frac{(c_k-\bar c)^2}{\bar c},\qquad\text{approximately }\chi^2_{m-1}\text{ under CSR}$$

(a reasonable approximation when $\bar c$ is at least about 5). Note that it equals $(m-1)$ times the **index of dispersion** $\text{VMR}=s^2/\bar c$ (the variance-to-mean ratio). A **large** value of $\chi^2$ indicates **clustering** (some cells far more populated than others), a **small** value indicates **regularity** (counts that are too even).

> 💡 **Worked by hand.** Four cells containing 1, 1, 1 and 9 points: $\bar c=3$, so $\chi^2=\frac{(-2)^2+(-2)^2+(-2)^2+6^2}{3}=\frac{12+36}{3}=16$ with 3 degrees of freedom: far beyond what chance produces (the critical value at 5% is 7.81). Four cells with 3 points each: $\chi^2=0$, perfect regularity. So the statistic measures how unequal the counts are.

```python hide-code
def quadrat_counts(pts, m=4):
    """Counts per cell of an m x m grid laid over the window."""
    bounds = np.linspace(0, SIDE, m + 1)
    H, _, _ = np.histogram2d(pts[:, 0], pts[:, 1], bins=[bounds, bounds])
    return H.ravel()

def quadrat_test(pts, m=4):
    c = quadrat_counts(pts, m)
    chi2 = ((c - c.mean()) ** 2).sum() / c.mean()
    df = len(c) - 1
    return {"chi2": chi2, "df": df, "VMR": c.var(ddof=1) / c.mean(),
            "p_clustered (large chi2)": stats.chi2.sf(chi2, df), "p_regular (small chi2)": stats.chi2.cdf(chi2, df)}

# the hand example
print("example (1, 1, 1, 9):", round(((np.array([1, 1, 1, 9]) - 3) ** 2).sum() / 3, 2), "| chi2(3) critical value at 5%:", round(stats.chi2.ppf(0.95, 3), 2))
res = pd.DataFrame({name: quadrat_test(pts) for name, pts in patterns.items()}).T
with pd.option_context("display.float_format", "{:.4g}".format, "display.width", 160):
    print(res.to_string())
print("\ncounts per cell of the clustered pattern (4 x 4):")
print(quadrat_counts(patterns["clustered (Thomas)"]).reshape(4, 4).astype(int))
```
<!--output-->
```text
example (1, 1, 1, 9): 16.0 | chi2(3) critical value at 5%: 7.81
                      chi2  df    VMR  p_clustered (large chi2)  p_regular (small chi2)
random (CSR)           8.8  15 0.5867                    0.8877                  0.1123
clustered (Thomas)   143.7  15  9.578                 4.342e-23                       1
regular (inhibition)     4  15 0.2667                    0.9977                0.002263

counts per cell of the clustered pattern (4 x 4):
[[ 1  0  1 11]
 [19  0  0  0]
 [12  2 14  1]
 [ 0  0  0 14]]
```

The test separates the three cases well: the **clustered** pattern has a very high statistic (VMR well above 1, tiny p-value for clustering), the **regular** pattern a very low one (VMR far below 1, very small p-value for regularity) and the **random** pattern an ordinary value.

> ⚠️ **The limits of the quadrat test.** (1) The result depends on the **size of the cells**: a cluster 1 km across can go unnoticed with 5 km cells. It is a test **at a single scale**. (2) It keeps only the counts and throws away the **position** information inside each cell. (3) The $\chi^2$ distribution is only an approximation when the counts are small. The **distance**-based methods that follow do not have these defects.

### 9.4.3 The nearest neighbor: the Clark–Evans index

For each point, let $d_i$ be the distance to its **nearest neighbor**. Under CSR with intensity $\lambda$, the probability that the nearest neighbor of a point is **beyond** the distance $r$ is the probability of finding **no** point in a disk of area $\pi r^2$, that is (a Poisson distribution with mean $\lambda\pi r^2$, evaluated at 0):

$$\mathbb P(d>r)=e^{-\lambda\pi r^2}\quad\Longrightarrow\quad G(r)=\mathbb P(d\le r)=1-e^{-\lambda\pi r^2}.$$

From this we get the mean nearest-neighbor distance, $\mathbb E[d]=\int_0^\infty e^{-\lambda\pi r^2}\,dr=\dfrac{1}{2\sqrt\lambda}$, and its variance, $\operatorname{Var}(d)=\dfrac{4-\pi}{4\pi\lambda}$. The **Clark–Evans index** compares the observed mean distance with that of chance:

$$R=\frac{\bar d_{\text{obs}}}{1/(2\sqrt{\hat\lambda})},\qquad \hat\lambda=\frac nA,$$

with $R=1$ for randomness, $R<1$ for clustering (neighbors are closer than expected) and $R>1$ for regularity. Since $\bar d$ is a mean of $n$ distances (assumed to be roughly independent), we obtain an approximately normal test $z=(\bar d-\mathbb E[d])/\sqrt{\operatorname{Var}(d)/n}$.

> ⚠️ **The edge effect.** This formula assumes an infinite plane. In a **finite window**, a point near the edge has fewer possible neighbors (there is nothing beyond), so its nearest neighbor is farther away on average: $\bar d$ is **overestimated** and $R$ is biased upward, which can lead us to conclude wrongly that the pattern is regular. Donnelly (1978) proposed a correction for a window of perimeter $P$: $\mathbb E[\bar d]=0.5\sqrt{A/n}+(0.0514+0.041/\sqrt n)\,P/n$ and $\operatorname{Var}(\bar d)=0.070\,A/n^2+0.037\,P\sqrt{A/n^5}$. Instead of taking it on trust, **let us check it by simulation**: we simulate 4,000 CSR patterns of 100 points in our window and compare the mean and the standard deviation of $\bar d$ with the two formulas.

```python hide-code
def nearest_distances(pts):
    D = distances(pts)
    np.fill_diagonal(D, np.inf)
    return D.min(axis=1)

rng = np.random.default_rng(1)
n0 = 100
dbar = np.array([nearest_distances(poisson_pattern(n0, rng)).mean() for _ in range(4000)])
P = 4 * SIDE
naive_mean = 0.5 * np.sqrt(AREA / n0)
don = 0.5 * np.sqrt(AREA / n0) + (0.0514 + 0.041 / np.sqrt(n0)) * P / n0
sd_naive = np.sqrt((4 - np.pi) / (4 * np.pi * n0 * (n0 / AREA)))
sd_don = np.sqrt(0.070 * AREA / n0 ** 2 + 0.037 * P * np.sqrt(AREA / n0 ** 5))
print(f"{'':30s}{'mean of d':>12s}{'std dev of d':>16s}")
print(f"{'simulation (4000 CSR patterns)':30s}{dbar.mean():12.4f}{dbar.std():16.4f}")
print(f"{'naive formula (infinite plane)':30s}{naive_mean:12.4f}{sd_naive:16.4f}")
print(f"{'Donnelly formula':30s}{don:12.4f}{sd_don:16.4f}")
```
<!--output-->
```text
                                 mean of d    std dev of d
simulation (4000 CSR patterns)      0.5224          0.0288
naive formula (infinite plane)      0.5000          0.0261
Donnelly formula                    0.5222          0.0291
```

The naive formula underestimates the mean (0.500 versus 0.522 simulated: a gap of a little over 4%) and the standard deviation; Donnelly's matches the simulation closely. Let us apply the Clark–Evans index to the three patterns with both versions, and add a third route that avoids any formula: a **Monte Carlo p-value**. We simulate $B=999$ CSR patterns of the same size in the **same window** and see where our $\bar d$ falls: the edge effect is taken into account automatically, since the simulated patterns suffer from it too.

```python hide-code
def clark_evans(pts, B=999, seed=7):
    n = len(pts)
    d = nearest_distances(pts).mean()
    R_naive = d / (0.5 * np.sqrt(AREA / n))
    E_don = 0.5 * np.sqrt(AREA / n) + (0.0514 + 0.041 / np.sqrt(n)) * P / n
    s_don = np.sqrt(0.070 * AREA / n ** 2 + 0.037 * P * np.sqrt(AREA / n ** 5))
    z_don = (d - E_don) / s_don
    rng = np.random.default_rng(seed)
    sim = np.array([nearest_distances(poisson_pattern(n, rng)).mean() for _ in range(B)])
    p_mc = 2 * (1 + min((sim <= d).sum(), (sim >= d).sum())) / (B + 1)      # two-sided
    return {"n": n, "mean_d": d, "R (naive)": R_naive, "R (Donnelly)": d / E_don, "z (Donnelly)": z_don,
            "p (Donnelly)": 2 * stats.norm.sf(abs(z_don)), "p (Monte Carlo)": min(1.0, p_mc)}

res = pd.DataFrame({name: clark_evans(pts) for name, pts in patterns.items()}).T
with pd.option_context("display.float_format", "{:.4g}".format, "display.width", 170):
    print(res.to_string())
```
<!--output-->
```text
                       n  mean_d  R (naive)  R (Donnelly)  z (Donnelly)  p (Donnelly)  p (Monte Carlo)
random (CSR)         100  0.5353      1.071         1.025        0.4506        0.6523            0.628
clustered (Thomas)    75  0.2026     0.3509        0.3336        -10.28     8.252e-25            0.002
regular (inhibition) 100   0.829      1.658         1.587         10.53     6.024e-26            0.002
```

The three routes agree for the clustered pattern (R far below 1) and for the regular pattern (R above 1). For the random pattern, the naive R is a little above 1 and might suggest slight regularity: this is the edge bias. Donnelly's correction brings it back close to 1.

**The whole $G$ function.** The Clark–Evans index summarizes all the distances by their mean. We can instead look at the **empirical cumulative distribution function** of the $d_i$, $\hat G(r)=\frac1n\#\{i:d_i\le r\}$, and compare it with the theoretical curve $1-e^{-\lambda\pi r^2}$, together with a **Monte Carlo envelope**: a band that, at each $r$, contains 95% of the curves obtained on simulated CSR patterns. If our curve leaves the band, complete randomness is called into question. A curve $\hat G$ that **rises faster** than chance indicates neighbors closer than expected (clustering); a curve that rises **more slowly** indicates repulsion.

```python hide-code
def G_emp(pts, rs):
    d = nearest_distances(pts)
    return np.array([(d <= r).mean() for r in rs])

rs_G = np.linspace(0, 1.6, 81)
rng = np.random.default_rng(11)
fig, axes = plt.subplots(1, 3, figsize=(12.5, 3.9), sharey=True)
rows = []
for ax, (name, pts), color in zip(axes, patterns.items(), [BLUE, ORANGE, AQUA]):
    n = len(pts)
    sims = np.array([G_emp(poisson_pattern(n, rng), rs_G) for _ in range(499)])
    low, high = np.percentile(sims, [2.5, 97.5], axis=0)
    theory = 1 - np.exp(-(n / AREA) * np.pi * rs_G ** 2)
    ax.fill_between(rs_G, low, high, color="#cfcfc8", alpha=0.8, label="CSR envelope (95%)")
    ax.plot(rs_G, theory, color="#555555", lw=1, ls="--", label="theory (infinite plane)")
    ax.plot(rs_G, G_emp(pts, rs_G), color=color, lw=2.2, label="observed")
    ax.set_title(name, fontsize=10); ax.set_xlabel("distance r (km)")
    outside = (G_emp(pts, rs_G) < low) | (G_emp(pts, rs_G) > high)
    rows.append({"pattern": name, "share of r outside envelope": outside.mean()})
axes[0].set_ylabel("G(r)")
axes[0].legend(frameon=False, fontsize=8, loc="lower right")
plt.tight_layout()
plt.savefig("figures/ch09-G-function.png", dpi=200, bbox_inches="tight")
print(pd.DataFrame(rows).round(3).to_string(index=False))
```
<!--output-->
```text
             pattern  share of r outside envelope
        random (CSR)                        0.000
  clustered (Thomas)                        0.741
regular (inhibition)                        0.531
```

![G function (share of points whose nearest neighbor is within r) for the three patterns, with the Monte Carlo envelope (gray band, 499 CSR patterns of the same size) and the theoretical curve for the infinite plane (dashed).](figures/ch09-G-function.png)

The random pattern stays inside the band; the clustered one rises much faster (its neighbors are close); the regular one is **zero** up to the inhibition distance (0.7 km), then rises sharply. Notice that the band is slightly shifted from the theoretical curve: it includes the edge effect. The band, not the dashed curve, is what you should look at.

### 9.4.4 Ripley's $K$ function

The $G$ function looks only at the **first** neighbor, hence at the smallest scale. To study several scales at once, Ripley proposed the $K$ function: $K(r)$ is the **average number of additional points** found within distance $r$ of a typical point, **divided by the intensity** $\lambda$:

$$K(r)=\frac1\lambda\;\mathbb E\big[\#\{\text{other points at distance}\le r\text{ from a typical point}\}\big].$$

Under CSR, the other points are distributed as a Poisson process, independently of the typical point (Slivnyak's property): the average number of other points in a disk of area $\pi r^2$ is $\lambda\pi r^2$, so

$$K_{\text{CSR}}(r)=\pi r^2.$$

In a clustered pattern, a typical point has **more** neighbors than expected at small distances: $K(r)>\pi r^2$. In a regular pattern, it has **fewer**: $K(r)<\pi r^2$. We prefer to plot the "stabilized" version $\;L(r)-r=\sqrt{K(r)/\pi}-r$, which is 0 under CSR and whose variance is roughly constant in $r$. The naive estimator is $\hat K(r)=\dfrac{A}{n(n-1)}\sum_{i\ne j}\mathbf 1\{d_{ij}\le r\}$.

> 💡 **Worked by hand.** Four addresses in the unit window ($A=1$): $(0.1,\ 0.1)$, $(0.2,\ 0.1)$, $(0.8,\ 0.8)$, $(0.85,\ 0.9)$. The first two are $0.1$ apart, the last two $\sqrt{0.05^2+0.1^2}\approx0.112$ apart, and all the other pairs more than $0.9$ apart. For $r=0.2$, there are 2 close pairs, hence 4 ordered pairs $(i,j)$ with $i\ne j$: $\hat K(0.2)=\frac{1}{4\times3}\times4=0.333$, whereas $\pi r^2=0.126$: the pattern is clearly clustered at this scale.

> ⚠️ **The edge effect, again.** A point close to the edge has part of its disk outside the window: we automatically see fewer neighbors there, and the naive estimator **underestimates** $K$ at large distances. The simplest correction is the **border method** (*reduced sample*): for a distance $r$, we count only around the points located at least $r$ from the edge (their disks lie entirely inside the window), that is, $n_r$ points:
> $$\hat K(r)=\frac{A}{(n-1)\,n_r}\sum_{i:\,b_i\ge r}\#\{j\ne i:\ d_{ij}\le r\},$$
> where $b_i$ is the distance from $i$ to the edge. It is almost unbiased, at the cost of losing data as $r$ grows: so we limit $r$ to about a quarter of the side of the window.

```python hide-code
def ripley_K(pts, rs, border=True):
    """Estimator of K, with or without edge correction (border method)."""
    n = len(pts)
    D = distances(pts)
    np.fill_diagonal(D, np.inf)
    b = np.minimum.reduce([pts[:, 0], SIDE - pts[:, 0], pts[:, 1], SIDE - pts[:, 1]])
    K = np.full(len(rs), np.nan)
    for k, r in enumerate(rs):
        keep = (b >= r) if border else np.ones(n, dtype=bool)
        nr = keep.sum()
        if nr > 0:
            K[k] = AREA * (D[keep] <= r).sum() / ((n - 1) * nr)
    return K

# Check on the hand example (unit window): the edge is ignored, to recover 0.333
P4 = np.array([[0.1, 0.1], [0.2, 0.1], [0.8, 0.8], [0.85, 0.9]])
D4 = distances(P4); np.fill_diagonal(D4, np.inf)
print("K(0.2) of the hand example:", round(1.0 * (D4 <= 0.2).sum() / (4 * 3), 4), "| pi r^2 =", round(np.pi * 0.2 ** 2, 4))

# The edge effect, measured: mean of K over 300 CSR patterns, with and without correction, at r = 2 km
rs = np.linspace(0.1, 2.0, 20)
rng = np.random.default_rng(3)
Kn, Kc = [], []
for _ in range(300):
    pts_sim = poisson_pattern(100, rng)                         # the same pattern serves both estimators
    Kn.append(ripley_K(pts_sim, rs, border=False))
    Kc.append(ripley_K(pts_sim, rs, border=True))
Kn, Kc = np.array(Kn), np.array(Kc)
print(f"at r = 2 km  ->  pi r^2 = {np.pi * 4:.2f} | mean without correction: {Kn[:, -1].mean():.2f} | mean with correction: {np.nanmean(Kc[:, -1]):.2f}")
```
<!--output-->
```text
K(0.2) of the hand example: 0.3333 | pi r^2 = 0.1257
at r = 2 km  ->  pi r^2 = 12.57 | mean without correction: 10.42 | mean with correction: 12.30
```

Without correction, the estimator clearly underestimates $K$ at 2 km: 10.4 on average instead of $\pi r^2=12.6$, which is 17% too low. With the border method, we get 12.3: a gap of only 2%. On to the application: we compare the curve $\hat L(r)-r$ of each pattern with an envelope obtained from 499 CSR patterns of the same size. For a **global** test (rather than a "pointwise" one), we use the statistic $T=\max_r|\hat L(r)-r|$, compared with its distribution under CSR.

```python hide-code
def L_centered(pts, rs):
    return np.sqrt(ripley_K(pts, rs) / np.pi) - rs

rng = np.random.default_rng(21)
fig, axes = plt.subplots(1, 3, figsize=(12.5, 3.9), sharey=True)
rows = []
for ax, (name, pts), color in zip(axes, patterns.items(), [BLUE, ORANGE, AQUA]):
    n = len(pts)
    sims = np.array([L_centered(poisson_pattern(n, rng), rs) for _ in range(499)])
    low, high = np.nanpercentile(sims, [2.5, 97.5], axis=0)
    obs = L_centered(pts, rs)
    T_obs = np.nanmax(np.abs(obs))
    T_sim = np.nanmax(np.abs(sims), axis=1)
    rows.append({"pattern": name, "observed T": T_obs, "simulated T (median)": np.median(T_sim),
                 "global p (Monte Carlo)": (1 + (T_sim >= T_obs).sum()) / (len(T_sim) + 1),
                 "mean L-r": np.nanmean(obs)})
    ax.fill_between(rs, low, high, color="#cfcfc8", alpha=0.8, label="CSR envelope (95%, pointwise)")
    ax.axhline(0, color="#555555", lw=1, ls="--")
    ax.plot(rs, obs, color=color, lw=2.2, label="observed")
    ax.set_title(name, fontsize=10); ax.set_xlabel("distance r (km)")
axes[0].set_ylabel("L(r) - r  (0 = complete randomness)")
axes[0].legend(frameon=False, fontsize=8, loc="lower left")
plt.tight_layout()
plt.savefig("figures/ch09-ripley.png", dpi=200, bbox_inches="tight")
with pd.option_context("display.float_format", "{:.4g}".format, "display.width", 170):
    print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
             pattern  observed T  simulated T (median)  global p (Monte Carlo)  mean L-r
        random (CSR)       0.092                0.1002                   0.672  -0.03473
  clustered (Thomas)       1.095                 0.133                   0.002    0.7666
regular (inhibition)         0.7                0.1023                   0.002   -0.2289
```

![Ripley's L(r) − r function for the three patterns, with the Monte Carlo envelope (gray band) obtained from 499 random patterns of the same size. Above 0: clustering; below: regularity.](figures/ch09-ripley.png)

Here is how to read it. The **random** pattern stays inside the band at all distances, and its global p-value is ordinary. The **clustered** pattern lies far above the band over the whole range, with a characteristic shape: the gap widens up to a **maximum around 1 km**, a scale of a few times the spread $\sigma=0.4$ km of the clusters, then shrinks as the disk of radius $r$ reaches beyond the cluster into sparser areas, where neighbors are no longer "in excess". The **regular** pattern is below the band at small distances, with a **minimum exactly at the inhibition distance** (0.7 km). This is no coincidence: as long as $r<0.7$ km, no pair of points is within $r$, so $\hat K(r)=0$ and $L(r)-r=-r$ (the descending line in the figure); beyond 0.7 km, neighbors appear and the curve climbs back toward the band.

> ⚠️ **Pointwise envelope ≠ global test.** A 95% band *at each $r$* is exceeded somewhere with a probability well above 5% if we look at many distances (this is the same problem as multiple testing). To **conclude**, use the **global** p-value of the statistic $T$; the band is there to **show** at which scales the departure occurs.

### 9.4.5 Beware: clustering or varying density?

Everything so far assumes that the **intensity is homogeneous**. This is the main pitfall of point processes. Imagine that customers tend to live near the shop, at the center of the window, because housing is denser there. Even if each of them chose an address **without regard to the others** (no interaction), the pattern will look clustered: many points in the center, few on the outskirts. The $K$ function does not distinguish **clustering** (points attract each other) from an **intensity that varies** (points pile up where the density is high).

```python hide-code
def inhomogeneous_pattern(n, rng, spread=2.5):
    """n independent points, but with a density that decreases from the center to the edges."""
    pts = []
    while len(pts) < n:
        p = rng.uniform(0, SIDE, size=2)
        if rng.random() < np.exp(-((p - SIDE / 2) ** 2).sum() / (2 * spread ** 2)):
            pts.append(p)
    return np.array(pts)

rng = np.random.default_rng(31)
inho = inhomogeneous_pattern(100, rng)
obs = L_centered(inho, rs)
sims = np.array([L_centered(poisson_pattern(100, rng), rs) for _ in range(499)])
T_obs, T_sim = np.nanmax(np.abs(obs)), np.nanmax(np.abs(sims), axis=1)
print(f"pattern with varying density, WITHOUT interaction: T = {T_obs:.3f} | global CSR p = {(1 + (T_sim >= T_obs).sum()) / 500:.3f}")
q = quadrat_counts(inho, 4).reshape(4, 4)
print("counts per cell (4 x 4):")
print(q.astype(int))

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.2))
ax1.scatter(inho[:, 0], inho[:, 1], s=16, color=VIOLET, edgecolor="white", linewidth=0.4)
ax1.set_xlim(0, SIDE); ax1.set_ylim(0, SIDE); ax1.set_aspect("equal")
ax1.set_title("100 independent addresses, denser in the center", fontsize=10); ax1.set_xlabel("x (km)"); ax1.set_ylabel("y (km)")
low, high = np.nanpercentile(sims, [2.5, 97.5], axis=0)
ax2.fill_between(rs, low, high, color="#cfcfc8", alpha=0.8, label="CSR envelope (95%)")
ax2.axhline(0, color="#555555", lw=1, ls="--")
ax2.plot(rs, obs, color=VIOLET, lw=2.2, label="observed")
ax2.set_xlabel("distance r (km)"); ax2.set_ylabel("L(r) - r"); ax2.set_title('The K function sees "clustering" that is not there', fontsize=10)
ax2.legend(frameon=False, fontsize=8, loc="upper left")
plt.tight_layout()
plt.savefig("figures/ch09-inhomogeneous.png", dpi=200, bbox_inches="tight")
```
<!--output-->
```text
pattern with varying density, WITHOUT interaction: T = 0.687 | global CSR p = 0.002
counts per cell (4 x 4):
[[ 3  8  2  1]
 [ 4 13 15  7]
 [ 5 10 11  6]
 [ 1  8  5  1]]
```

![Left: 100 addresses independent of one another, but with a density that decreases from the center to the edges. Right: the function L(r) − r leaves the envelope of complete randomness, even though there is no interaction between the points.](figures/ch09-inhomogeneous.png)

The test rejects complete randomness although **no point attracts the others**. The apparent clustering is entirely due to the variation in density. The remedy is to compare not with a homogeneous CSR but with an **inhomogeneous Poisson process** with estimated intensity $\hat\lambda(s)$ (by kernel smoothing, for example), and to use the **inhomogeneous $K$** function of Baddeley, Møller and Waagepetersen. It is not covered in this chapter (we have not implemented it); remember the principle: **we can speak of clustering between points only after accounting for the varying density**. This distinction between a *first-order effect* (the intensity) and a *second-order effect* (the interaction) is at the heart of point pattern modeling.

> 💡 **Back to the owner's question.** To know whether local customers are **really** clustered around the shop, the owner cannot rely on a $K$ test alone: the first question is whether the population density varies, that is, whether residents themselves are more numerous near the shop. A customer pattern that simply reproduces the distribution of the **population** says nothing about customer behavior. The useful comparison is with residents who are **not customers** (a "control" pattern) or with a population density map.

> ✅ **Key takeaways.**
> - A **point pattern** is a phenomenon whose **positions** are random. The reference is **complete spatial randomness**: a homogeneous Poisson process (Poisson counts, independence between disjoint regions, uniform points given their number).
> - **Quadrats**: $\chi^2=\sum(c_k-\bar c)^2/\bar c$ (approximately $\chi^2_{m-1}$); simple, but depends on the size of the cells.
> - **Nearest neighbor**: $G(r)=1-e^{-\lambda\pi r^2}$ under CSR, $\mathbb E[d]=1/(2\sqrt\lambda)$; Clark–Evans index $R<1$ for clustering, $R>1$ for regularity. A finite window biases $R$ (**edge effect**): correct it (Donnelly) or, better, use a **Monte Carlo p-value** in the same window.
> - **Ripley's $K$ function**: $K_{\text{CSR}}(r)=\pi r^2$; $L(r)-r$ above 0 for clustering, below for regularity; an **edge correction** is essential; use a **global** test, not a pointwise band.
> - **A varying intensity mimics clustering**: before concluding that there is an interaction, account for the density.

> 📒 **Practice.** Workbook, chapter 9: applications 9.6 and 9.7, exercises 9.10 and 9.12.
