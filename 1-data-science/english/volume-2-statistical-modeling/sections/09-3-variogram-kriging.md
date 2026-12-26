## 9.3 Variogram and kriging

> 💡 **Intuition.** The owner wants to promise a delivery time to a customer in a neighborhood where nobody has ever received a delivery. What can we say? Deliveries **close** to that address are informative, those far away are less so, and two deliveries next door to each other repeat themselves (they carry roughly the same information). The **variogram** measures how fast the resemblance between two measurements fades as the distance grows. **Kriging** uses it to build, at any point, the **best weighted average** of the neighboring measurements, with a **margin of error**.

### 9.3.1 From correlation between neighbors to a function of distance

In 9.2, the resemblance between neighbors was summarized by a single number (Moran's I) for a fixed definition of the neighborhood. In geostatistics, we describe the whole curve: *how resemblance depends on the distance $h$ between two points*.

The basic model writes the measurement at a point $s$ of the plane as the sum of a mean level, a field that varies smoothly and a measurement noise:

$$Z(s)=\mu+S(s)+\varepsilon(s).$$

We assume that the field is **stationary**: its mean $\mu$ is the same everywhere, and the dependence between two points depends only on the **vector** that separates them, not on where they are. (The minimal assumption, called *intrinsic*, only requires the **differences** $Z(s+h)-Z(s)$ to be stationary.) We then define the **semivariogram**

$$\gamma(h)=\tfrac12\,\mathbb E\big[(Z(s+h)-Z(s))^2\big],$$

half the mean squared difference between two measurements separated by $h$. It is zero at the origin ($\gamma(0)=0$) and usually increases with $h$: the farther apart two points are, the less they resemble each other. Three numbers describe the curve:

- the **nugget** $c_0$: the value of $\gamma$ just after 0. It combines the measurement noise and the variations at a scale smaller than the minimum distance between points. Even two very close measurements are not perfectly alike;
- the **sill**: the value of $\gamma$ once the curve levels off. It is the total variance of the process ($c_0+c$);
- the **range** $a$: the distance beyond which two points resemble each other no more than chance would have it: two points farther apart than the range are (almost) independent.

> 📐 **Link with the covariance.** If the process has finite variance $C(0)$ and covariance $C(h)=\operatorname{Cov}(Z(s),Z(s+h))$, then
> $$\gamma(h)=\tfrac12\operatorname{Var}\big(Z(s+h)-Z(s)\big)=\tfrac12\big[C(0)+C(0)-2C(h)\big]=C(0)-C(h).$$
> So the variogram is the covariance "turned upside down": $\gamma$ goes up when $C$ goes down, and the sill equals $C(0)$. The variogram is more general (it also exists when the variance is infinite) and it can be **computed directly from the data**, which explains why it is the standard tool.

**Worked by hand.** Four measurements on a line, at positions 0, 1, 2 and 3 km, with values 2, 3, 5 and 4. At a distance of 1 km there are three pairs (0-1, 1-2, 2-3), whose squared differences are $(3-2)^2=1$, $(5-3)^2=4$ and $(4-5)^2=1$: $\hat\gamma(1)=\frac{1+4+1}{2\times3}=1.0$. At 2 km, two pairs (0-2, 1-3): $\frac{(5-2)^2+(4-3)^2}{2\times2}=\frac{9+1}{4}=2.5$. At 3 km, a single pair: $\hat\gamma(3)=\frac{(4-2)^2}{2}=2.0$. The divisor is **twice the number of pairs**, hence the "semi" in the name.

### 9.3.2 The empirical variogram

With $n$ points, the classical estimator of the semivariance at distance $h$ is

$$\hat\gamma(h)=\frac{1}{2\,|N(h)|}\sum_{(i,j)\in N(h)}(z_i-z_j)^2,$$

where $N(h)$ is the set of pairs whose distance is "roughly" $h$ (we cut the distances into **bins** of fixed width) and $|N(h)|$ is their number. We programmed it (workbook, application 9.4) and first validated it on the four points above: here is its output, with the number of pairs in each bin.

```python hide-code
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats, optimize

def distances(P, Q=None):
    Q = P if Q is None else Q
    return np.sqrt(((P[:, None, :] - Q[None, :, :]) ** 2).sum(axis=2))

def empirical_variogram(coords, z, width=5.0, hmax=50.0, angle=None, tol=22.5):
    """Empirical semivariogram by distance bins. If `angle` (in degrees, 0 = east, 90 = north)
    is given, only the pairs oriented in that direction are kept (within +/- tol degrees)."""
    n = len(z)
    i, j = np.triu_indices(n, 1)
    h = distances(coords)[i, j]
    g = 0.5 * (z[i] - z[j]) ** 2
    keep = np.ones(len(h), dtype=bool)
    if angle is not None:
        theta = np.degrees(np.arctan2(coords[j, 1] - coords[i, 1], coords[j, 0] - coords[i, 0])) % 180
        gap = np.abs(theta - angle)
        keep = np.minimum(gap, 180 - gap) <= tol
    bins = np.arange(0, hmax + width, width)
    rows = []
    for a, b in zip(bins[:-1], bins[1:]):
        m = keep & (h > a) & (h <= b)
        if m.any():
            rows.append({"h": h[m].mean(), "gamma": g[m].mean(), "pairs": int(m.sum())})
    return pd.DataFrame(rows)

# Validation on the four points of the hand example (1 km bins)
P4 = np.array([[0.0, 0], [1, 0], [2, 0], [3, 0]])
z4 = np.array([2.0, 3, 5, 4])
print(empirical_variogram(P4, z4, width=1.0, hmax=3.0).to_string(index=False))
```
<!--output-->
```text
  h  gamma  pairs
1.0    1.0      3
2.0    2.5      2
3.0    2.0      1
```

The three rows match our hand calculations: 1.0, 2.5 and 2.0. Now for the 200 deliveries. They were produced by a generator (`build/data_ch09.py`, rebuilt in the workbook, application 9.4) whose settings are the **truth** we will try to recover (we will look at it only after the analysis): a stationary Gaussian random field with exponential covariance, observed with measurement noise. The 200 delivery times have a mean of 4.27 days and a variance of 1.21 days².

```python hide
def deliveries(seed=27, n=200, side=100.0, sill=1.0, a=12.0, nugget=0.4, mean=4.0):
    rng = np.random.default_rng(seed)
    g = np.linspace(2, side - 2, 25)                          # 25 x 25 prediction grid
    gx, gy = np.meshgrid(g, g)
    grid = np.column_stack([gx.ravel(), gy.ravel()])
    obs = rng.uniform(0, side, size=(n, 2))
    pts = np.vstack([obs, grid])
    C = sill * np.exp(-distances(pts) / a)                     # exponential covariance C(h) = sill * exp(-h/a)
    field = mean + np.linalg.cholesky(C + 1e-8 * np.eye(len(pts))) @ rng.normal(size=len(pts))
    z = field[:n] + rng.normal(0, np.sqrt(nugget), n)         # field + measurement noise (the nugget)
    df = pd.DataFrame({"x": np.round(obs[:, 0], 2), "y": np.round(obs[:, 1], 2), "delivery_days": np.round(z, 3)})
    df["fold"] = rng.permutation(np.arange(n) % 5)            # 5 folds for cross-validation
    truth = pd.DataFrame({"x": grid[:, 0], "y": grid[:, 1], "field": field[n:]})
    return df, truth

deliv, truth = deliveries()
file = pd.read_csv("data/ch09-deliveries.csv")
print("identical to the file provided:", np.allclose(deliv[["x", "y", "delivery_days"]], file[["x", "y", "delivery_days"]]))
coords = deliv[["x", "y"]].to_numpy()
z = deliv["delivery_days"].to_numpy()
print(f"n = {len(z)} | mean = {z.mean():.2f} days | variance = {z.var(ddof=1):.2f}")
```
<!--output-->
```text
identical to the file provided: True
n = 200 | mean = 4.27 days | variance = 1.21
```

Let us compute the empirical variogram of these data, with 5 km bins up to 50 km (half the size of the domain: beyond that, pairs become scarce and depend on the shape of the domain; this is the usual rule of thumb).

```python hide-code
emp = empirical_variogram(coords, z, width=5.0, hmax=50.0)
print(emp.round(3).to_string(index=False))
```
<!--output-->
```text
     h  gamma  pairs
 3.328  0.473    139
 7.817  0.784    384
12.655  1.057    683
17.572  1.265    849
22.550  1.250    992
27.537  1.190   1193
32.569  1.150   1278
37.539  1.211   1237
42.466  1.373   1332
47.408  1.426   1343
```

The table shows a variogram that **rises and then levels off**: the behavior expected of a stationary process. Notice too that the number of pairs grows with distance (there are many more distant pairs than close pairs), so that the first bins, precisely the ones that matter most for estimating the nugget, are also the least reliable.

> ⚠️ **The empirical variogram is noisy.** Each point $\hat\gamma(h)$ is an average of squared differences, an estimator that is sensitive to extreme values and strongly **correlated** from one bin to the next (the same points take part in many pairs). The choice of the bin width is a compromise: narrow bins give a detailed but noisy curve, while wide bins blur the shape near the origin. Robust estimators exist (Cressie–Hawkins, which uses the square root of the absolute differences), but the classical estimator remains the reference for roughly Gaussian data.

### 9.3.3 Variogram models and fitting

A set of 10 points cannot be used directly: we need a **function** $\gamma(h)$ for every distance $h$, and not just any function. It must guarantee that a variance computed with it is never negative (we say that $-\gamma$ must be *conditionally positive definite*). So we do not pick a curve at random: we use a family of **valid** models. Three are standard, where $c_0$ is the nugget, $c$ the partial sill (total sill $c_0+c$) and $a$ the range parameter:

| Model | $\gamma(h)$ for $h>0$ | Practical range | Shape near the origin |
|---|---|---|---|
| **Spherical** | $c_0+c\left(\frac{3h}{2a}-\frac{h^3}{2a^3}\right)$ if $h<a$, otherwise $c_0+c$ | $a$ (reached exactly) | linear |
| **Exponential** | $c_0+c\,(1-e^{-h/a})$ | $3a$ (95% of the sill) | linear |
| **Gaussian** | $c_0+c\,(1-e^{-(h/a)^2})$ | $\sqrt3\,a$ | **parabolic** (very smooth) |

The **practical range** is the distance at which the variogram reaches 95% of its sill. By convention it is $a$ for the spherical model (which reaches its sill exactly there), $3a$ for the exponential (which never quite reaches its sill) and $\sqrt 3\,a$ for the Gaussian. The behavior near the origin reflects how smooth the phenomenon is: a linear variogram corresponds to a continuous but rough field, a parabolic variogram to a very smooth field.

To fit a model, we look for the $(c_0,c,a)$ that bring the model close to the empirical points by **weighted least squares**. Bins with many pairs are more reliable, and those where $\gamma$ is small have a lower variance, hence the (Cressie) weights $|N(h)|/\gamma_{\text{model}}(h)^2$. Writing $N_k$ for the number of pairs in bin $k$, we minimize $\sum_k N_k\big(\hat\gamma_k/\gamma_k(\theta)-1\big)^2$.

```python hide-code
def gamma_sph(h, c0, c, a):
    h = np.asarray(h, dtype=float)
    g = np.where(h < a, c0 + c * (1.5 * h / a - 0.5 * (h / a) ** 3), c0 + c)
    return np.where(h > 0, g, 0.0)

def gamma_exp(h, c0, c, a):
    h = np.asarray(h, dtype=float)
    return np.where(h > 0, c0 + c * (1 - np.exp(-h / a)), 0.0)

def gamma_gau(h, c0, c, a):
    h = np.asarray(h, dtype=float)
    return np.where(h > 0, c0 + c * (1 - np.exp(-(h / a) ** 2)), 0.0)

MODELS = {"spherical": gamma_sph, "exponential": gamma_exp, "Gaussian": gamma_gau}
PRACTICAL_RANGE = {"spherical": lambda a: a, "exponential": lambda a: 3 * a, "Gaussian": lambda a: np.sqrt(3) * a}

def fit_variogram(emp, model, v0=None):
    """Fits (c0, c, a) by weighted least squares (Cressie weights); returns the parameters and the criterion."""
    h, g, N = emp["h"].to_numpy(), emp["gamma"].to_numpy(), emp["pairs"].to_numpy()
    v = g.max() if v0 is None else v0
    def residuals(p):
        return np.sqrt(N) * (g / np.maximum(model(h, *p), 1e-9) - 1)
    best = None
    for a0 in (h.max() / 6, h.max() / 3, h.max() / 1.5):          # several starts: the criterion is not convex
        r = optimize.least_squares(residuals, x0=[0.1 * v, v, a0], bounds=([0, 1e-6, 1e-3], [10 * v, 10 * v, 10 * h.max()]))
        if best is None or r.cost < best.cost:
            best = r
    return best.x, 2 * best.cost

rows, fits = [], {}
for name, f in MODELS.items():
    p, crit = fit_variogram(emp, f)
    fits[name] = p
    rows.append({"model": name, "nugget": p[0], "partial_sill": p[1], "total_sill": p[0] + p[1],
                 "param_a": p[2], "practical_range_km": PRACTICAL_RANGE[name](p[2]), "criterion": crit})
with pd.option_context("display.float_format", "{:.3f}".format, "display.width", 150):
    print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
      model  nugget  partial_sill  total_sill  param_a  practical_range_km  criterion
  spherical   0.215         1.065       1.280   20.792              20.792     48.096
exponential   0.038         1.277       1.315    8.136              24.407     47.196
   Gaussian   0.390         0.893       1.283   10.436              18.075     48.425
```

The three models suggest similar **total sills** (between 1.28 and 1.32), but different splits between nugget and range: the exponential model finds an almost zero nugget and a practical range of about 24 km, the Gaussian a nugget of 0.39 and a range of 18 km. Their fitting **criteria** are very close (47.2 for the exponential, 48.1 and 48.4 for the other two): the exponential is slightly better, but **the data cannot settle** which shape is right. Let us look at them on the figure.

```python hide
BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"
hh = np.linspace(0.01, 50, 300)
fig, ax = plt.subplots(figsize=(7.4, 4.6))
ax.scatter(emp["h"], emp["gamma"], s=np.sqrt(emp["pairs"]) * 3, color="#444444", zorder=3, label="empirical (size = no. of pairs)")
for (name, f), color in zip(MODELS.items(), [AQUA, ORANGE, VIOLET]):
    ax.plot(hh, f(hh, *fits[name]), color=color, lw=2, label=name)
ax.axhline(z.var(ddof=1), color="#999999", lw=0.8, ls="--")
ax.annotate("empirical variance of the data", (0.5, z.var(ddof=1)), xytext=(4, 4), textcoords="offset points", ha="left", fontsize=8, color="#666666")
ax.set_xlabel("distance h (km)"); ax.set_ylabel("semivariance  γ(h)  (days²)")
ax.set_title("Empirical variogram of the delivery times and three fitted models")
ax.set_xlim(0, 52); ax.set_ylim(0, None)
ax.legend(frameon=False, loc="lower right", fontsize=8)
plt.tight_layout()
plt.savefig("figures/ch09-variogram.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Empirical variogram (points, whose size grows with the number of pairs) and three fitted models. The dashed line is the empirical variance of the data, close to the sill.](figures/ch09-variogram.png)

> 🧪 **The ground truth.** The data are simulated, so we know the right answer. It is a field with exponential covariance $C(h)=1.0\,e^{-h/12}$, that is, a partial sill $c=1.0$ and a parameter $a=12$ (practical range 36 km), observed with a **nugget** of $0.4$ (total sill $1.4$). Compare this with the "exponential" row of the table: the **total sill** is recovered well (1.32 versus 1.4), but the **nugget** is badly underestimated (0.04 versus 0.4), and so is the **practical range** (24 km versus 36 km). What is easy to estimate is the total variance; what is hard is how it splits between measurement noise and spatial dependence. What follows shows that this is not a quirk of our draw.

**Is this fit typical?** A single series of 200 measurements is a single draw; it is fair to wonder what would happen with other draws of the same process. Let us run the experiment: we repeat the simulation with 30 different seeds, refit the exponential model each time and look at the spread of the estimated parameters.

```python hide-code
draws = []
for s in range(100, 130):
    d_s, _ = deliveries(seed=s)
    e_s = empirical_variogram(d_s[["x", "y"]].to_numpy(), d_s["delivery_days"].to_numpy())
    p, _ = fit_variogram(e_s, gamma_exp)
    draws.append({"nugget": p[0], "partial_sill": p[1], "param_a": p[2], "practical_range": 3 * p[2], "total_sill": p[0] + p[1]})
draws = pd.DataFrame(draws)
truth_p = {"nugget": 0.4, "partial_sill": 1.0, "param_a": 12.0, "practical_range": 36.0, "total_sill": 1.4}
summary = pd.DataFrame({"truth": pd.Series(truth_p), "median": draws.median(), "10th pct": draws.quantile(0.10), "90th pct": draws.quantile(0.90)})
print(summary.round(2).to_string())
```
<!--output-->
```text
                 truth  median  10th pct  90th pct
nugget             0.4    0.35      0.10      0.54
partial_sill       1.0    1.04      0.78      1.38
param_a           12.0    9.64      5.29     17.33
practical_range   36.0   28.92     15.88     52.00
total_sill         1.4    1.38      1.05      1.63
```

> ⚠️ **What to remember from this experiment.** Over 30 draws, the total sill is estimated fairly precisely (median 1.38 for a true value of 1.4), but the nugget varies from 0.10 to 0.54 (between the 10th and the 90th percentile) and the practical range from 16 to 52 km, for true values of 0.4 and 36 km. The **median** of the practical range (29 km) is itself below the truth: the fit tends to underestimate it. The nugget of our draw (0.04) is in the lower tail of the distribution; its range (24 km), a little below the median, is quite ordinary. So even with 200 points, the variogram parameters are **imprecise**: the nugget and the range are especially hard to identify, because both are decided in the very first distance bins, which contain few pairs. This is not a flaw in the program, it is the nature of the problem. Two practical consequences: (1) never present a fitted variogram as an established fact, and (2) as we will see, **kriging** predictions are fortunately not very sensitive to small errors in the variogram.

### 9.3.4 Kriging: the best weighted average

We want to predict $Z(s_0)$ at a point $s_0$ where we have not measured. Let us look for a predictor in the form of a **weighted average** of the $n$ measurements:

$$\hat Z(s_0)=\sum_{i=1}^n\lambda_i\,Z(s_i),\qquad \sum_i\lambda_i=1.$$

The constraint $\sum\lambda_i=1$ guarantees that the predictor is **unbiased** when the mean $\mu$ is constant *but unknown* (this is **ordinary kriging**): $\mathbb E[\hat Z]=\mu\sum\lambda_i=\mu$. Among all possible weights, we want those that **minimize the mean squared error** $\mathbb E[(\hat Z(s_0)-Z(s_0))^2]$.

> 📐 **Derivation.** Thanks to the constraint, the error can be rewritten $Z(s_0)-\hat Z(s_0)=\sum_i\lambda_i\big(Z(s_0)-Z(s_i)\big)$: it is a combination of **increments**, whose moments we know from the variogram. For two increments $a=Z(s_0)-Z(s_i)$ and $b=Z(s_0)-Z(s_j)$, we have $ab=\tfrac12\big[a^2+b^2-(a-b)^2\big]$ and $a-b=Z(s_j)-Z(s_i)$, so $\mathbb E[ab]=\gamma_{i0}+\gamma_{j0}-\gamma_{ij}$, writing $\gamma_{ij}=\gamma(\|s_i-s_j\|)$. Using $\sum\lambda=1$, it follows that
>
> $$\sigma_K^2(\lambda)=\sum_i\sum_j\lambda_i\lambda_j(\gamma_{i0}+\gamma_{j0}-\gamma_{ij})=2\sum_i\lambda_i\gamma_{i0}-\sum_i\sum_j\lambda_i\lambda_j\gamma_{ij}=2\lambda^\top\gamma_0-\lambda^\top\Gamma\lambda,$$
>
> where $\Gamma=(\gamma_{ij})$ and $\gamma_0=(\gamma_{i0})_i$. We minimize under the constraint $\mathbf 1^\top\lambda=1$ with a **Lagrange multiplier** $m$ (as in volume I, section 1.3.5): $\mathcal L=2\lambda^\top\gamma_0-\lambda^\top\Gamma\lambda-2m(\mathbf 1^\top\lambda-1)$. Setting the gradient in $\lambda$ to zero: $\gamma_0-\Gamma\lambda-m\mathbf 1=0$. So the system to solve is
>
> $$\begin{pmatrix}\Gamma&\mathbf 1\\\mathbf 1^\top&0\end{pmatrix}\begin{pmatrix}\lambda\\m\end{pmatrix}=\begin{pmatrix}\gamma_0\\1\end{pmatrix},\qquad\boxed{\hat Z(s_0)=\lambda^\top Z},\qquad\boxed{\sigma_K^2=\lambda^\top\gamma_0+m}.$$
>
> (For the variance: $\Gamma\lambda=\gamma_0-m\mathbf 1$ gives $\lambda^\top\Gamma\lambda=\lambda^\top\gamma_0-m$, so $\sigma_K^2=2\lambda^\top\gamma_0-(\lambda^\top\gamma_0-m)=\lambda^\top\gamma_0+m$.)

Three things to notice in this system. (1) The weights depend **on the distances between the measurement points** (the matrix $\Gamma$, which knows that two neighboring points are redundant) *and* on the distance from each point to the target ($\gamma_0$): this is more than simple inverse-distance weighting. (2) The kriging variance $\sigma_K^2$ depends **only on the geometry and the variogram**, not on the measured values. (3) The system is linear, of size $(n+1)$: a single call to `numpy.linalg.solve`.

**Worked by hand.** Take the simplest case: one dimension, a **linear** variogram $\gamma(h)=h$, two measurement points at $x=0$ (value 10) and $x=3$ (value 16), and a target at $x=1$. Then $\Gamma=\begin{pmatrix}0&3\\3&0\end{pmatrix}$ and $\gamma_0=(1,2)^\top$. The system reads $3\lambda_2+m=1$, $3\lambda_1+m=2$, $\lambda_1+\lambda_2=1$. Subtracting the first equation from the second, $3(\lambda_1-\lambda_2)=1$, so $\lambda_1=\tfrac23$, $\lambda_2=\tfrac13$ and $m=0$. The prediction is $\tfrac23\times10+\tfrac13\times16=12$ and the variance $\lambda^\top\gamma_0+m=\tfrac23+\tfrac23+0=\tfrac43$. This result carries a lesson: **in this particular case, kriging is linear interpolation** (from 10 to 16 over three km, hence 12 at 1 km). Let us check it in a few lines: the bordered system is built by blocks and solved in a single call.

```python hide
def ordinary_kriging(coords, z, targets, model, params):
    """Ordinary kriging: returns predictions, kriging variances and weights (one column per target)."""
    n = len(z)
    G = model(distances(coords), *params)                        # Gamma (zero diagonal)
    A = np.zeros((n + 1, n + 1))
    A[:n, :n] = G
    A[:n, n] = 1.0
    A[n, :n] = 1.0
    g0 = model(distances(coords, targets), *params)              # gamma_0, one column per target
    B = np.vstack([g0, np.ones((1, targets.shape[0]))])
    sol = np.linalg.solve(A, B)
    lam, m = sol[:n], sol[n]
    pred = lam.T @ z
    var = (lam * g0).sum(axis=0) + m
    return pred, var, lam

linear = lambda h, slope: np.where(np.asarray(h) > 0, slope * np.asarray(h), 0.0)
pred, var, lam = ordinary_kriging(np.array([[0.0, 0], [3, 0]]), np.array([10.0, 16.0]), np.array([[1.0, 0]]), linear, (1.0,))
print("weights:", lam.ravel().round(4), "| prediction:", pred.round(4), "| variance:", var.round(4))
```
<!--output-->
```text
weights: [0.6667 0.3333] | prediction: [12.] | variance: [1.3333]
```

```python
x, z1, x0 = np.array([0.0, 3.0]), np.array([10.0, 16.0]), 1.0           # two measurements, one target
gam = lambda h: np.abs(h)                                                 # linear variogram  γ(h) = h
A = np.block([[gam(x[:, None] - x[None, :]), np.ones((2, 1))],            # bordered matrix  [[Γ, 1], [1ᵀ, 0]]
              [np.ones((1, 2)), np.zeros((1, 1))]])
sol = np.linalg.solve(A, np.append(gam(x - x0), 1.0))                     # right-hand side  (γ0, 1)
lam, m = sol[:2], sol[2]
print("weights:", lam.round(4), "| prediction:", round(float(lam @ z1), 4), "| variance:", round(float(lam @ gam(x - x0) + m), 4))
```
<!--output-->
```text
weights: [0.6667 0.3333] | prediction: 12.0 | variance: 1.3333
```

We recover the weights $\frac23,\frac13$, the prediction 12 and the variance $\frac43$ of the hand calculation. Back to the deliveries, with the fitted **exponential** model. Let us first predict at one specific point, for example the address $(40,\,60)$, and examine the weights.

```python hide-code
mod, par = gamma_exp, fits["exponential"]
target = np.array([[40.0, 60.0]])
pred, var, lam = ordinary_kriging(coords, z, target, mod, par)
lam = lam.ravel()
dist = distances(coords, target).ravel()
order = np.argsort(-np.abs(lam))[:6]
print(f"prediction at (40, 60): {pred[0]:.2f} days | kriging standard deviation: {np.sqrt(var[0]):.2f} days")
print("sum of the weights:", round(lam.sum(), 6), "| negative weights:", int((lam < 0).sum()), "out of", len(lam),
      f"| smallest: {lam.min():.3f} | largest: {lam.max():.3f}")
print(pd.DataFrame({"distance_km": dist[order], "weight": lam[order], "delivery_days": z[order]}).round(3).to_string(index=False))
```
<!--output-->
```text
prediction at (40, 60): 4.75 days | kriging standard deviation: 0.77 days
sum of the weights: 1.0 | negative weights: 29 out of 200 | smallest: -0.026 | largest: 0.532
 distance_km  weight  delivery_days
       2.724   0.532          4.753
       4.740   0.158          4.849
       6.420   0.105          3.997
       8.405   0.102          5.156
      11.762   0.054          5.439
      11.745   0.032          3.196
```

The largest weights go to the deliveries **closest** to the target (the largest, 0.53, belongs to the one 2.7 km away), they sum to 1, and 29 of the 200 weights are **negative** (but very small, as the smallest of them shows): this is not an anomaly. When one point hides others behind it (the *screening effect*), kriging can give a slightly negative weight to the hidden point. An ordinary average would never do that.

> 💡 **Kriging is an exact interpolator.** If the target is one of the measurement points, the system gives weight 1 to that point and 0 to the others: the prediction returns the measurement and the variance is zero. This is true here even with a nugget, because we treat it as a property of the measurement (the measured point is known). If instead the nugget represents noise that we want to *filter out*, we use a variant that smooths instead of interpolating (not covered here).

### 9.3.5 A prediction map and an uncertainty map

Let us now predict at each of the 625 points of a regular grid (the `truth` dataset also contains the **true** field at these points, thanks to the simulation) and compare three methods: the **global mean**, **inverse distance squared** weighting (IDW, a weighted average without a variogram) and kriging.

```python hide-code
grid = truth[["x", "y"]].to_numpy()
pred_k, var_k, _ = ordinary_kriging(coords, z, grid, mod, par)

def idw(coords, z, targets, power=2.0):
    d = np.maximum(distances(targets, coords), 1e-9)
    w = 1.0 / d ** power
    return (w * z).sum(axis=1) / w.sum(axis=1)

pred_i = idw(coords, z, grid)
true = truth["field"].to_numpy()
rmse = lambda a, b: float(np.sqrt(np.mean((a - b) ** 2)))
print("RMSE against the TRUE field on the 625 grid points:")
print(f"  global mean        : {rmse(np.full_like(true, z.mean()), true):.3f}")
print(f"  inverse distance^2 : {rmse(pred_i, true):.3f}")
print(f"  ordinary kriging   : {rmse(pred_k, true):.3f}")
print(f"kriging standard deviation: from {np.sqrt(var_k.min()):.2f} to {np.sqrt(var_k.max()):.2f} days (mean {np.sqrt(var_k).mean():.2f})")
```
<!--output-->
```text
RMSE against the TRUE field on the 625 grid points:
  global mean        : 0.916
  inverse distance^2 : 0.671
  ordinary kriging   : 0.645
kriging standard deviation: from 0.35 to 1.08 days (mean 0.77)
```

Let us draw the true field, the kriging prediction and the kriging standard deviation.

```python hide
fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.4))
vmin, vmax = min(true.min(), pred_k.min()), max(true.max(), pred_k.max())
maps = [(true, "True field (known by simulation)", "Oranges", dict(vmin=vmin, vmax=vmax)),
        (pred_k, "Kriging: prediction", "Oranges", dict(vmin=vmin, vmax=vmax)),
        (np.sqrt(var_k), "Kriging: error standard deviation", "Purples", {})]
for ax, (field, title, cmap, kw) in zip(axes, maps):
    im = ax.imshow(field.reshape(25, 25), origin="lower", extent=(0, 100, 0, 100), cmap=cmap, **kw)
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("x (km)")
    fig.colorbar(im, ax=ax, shrink=0.78)
    if "standard deviation" in title:
        ax.scatter(coords[:, 0], coords[:, 1], s=5, color="#222222", alpha=0.6)
axes[0].set_ylabel("y (km)")
plt.tight_layout()
plt.savefig("figures/ch09-kriging.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![From left to right: the true field of delivery times (known because it is simulated), the ordinary kriging prediction from the 200 measurements, and the standard deviation of the kriging error (the black dots are the 200 measured deliveries). Uncertainty is low near the measurements and rises in the areas far from them.](figures/ch09-kriging.png)

Against the true field, kriging has a root mean squared error of 0.645 days, versus 0.916 for the global mean (30% less) and 0.671 for inverse distance: IDW does almost as well (a 4% gap), a reminder that a well-chosen weighted average is already a good predictor. The decisive advantage of kriging is not there, but in the map on the right. The map in the center reproduces the large structures of the true field, only smoother (kriging is an average: it **smooths**, and so it underestimates the extremes). The map on the right is specific to kriging: it says **where the prediction is reliable**, before a single delivery has been made there. In practice, this is the map that guides the choice of the **next measurement points**: we go and measure where the uncertainty is greatest.

What does this uncertainty depend on? Let us measure it: for each grid point, we take the distance to the nearest measurement point and look at how the kriging standard deviation changes with it, then we compare the points close to an edge of the domain with the others.

```python hide-code
dmin = distances(grid, coords).min(axis=1)                       # distance to the nearest measured point
sd_k = np.sqrt(var_k)
edge = np.minimum.reduce([grid[:, 0], 100 - grid[:, 0], grid[:, 1], 100 - grid[:, 1]])
print("correlation between the kriging standard deviation and the distance to the nearest point:", round(np.corrcoef(sd_k, dmin)[0, 1], 3))
for a_, b_ in [(0, 2), (2, 4), (4, 6), (6, 10)]:
    m = (dmin >= a_) & (dmin < b_)
    print(f"  grid points {a_}-{b_} km from a measurement: {int(m.sum()):3d} points, mean standard deviation {sd_k[m].mean():.2f} days")
print(f"mean standard deviation within 8 km of an edge: {sd_k[edge < 8].mean():.3f} | in the interior: {sd_k[edge >= 8].mean():.3f}")
```
<!--output-->
```text
correlation between the kriging standard deviation and the distance to the nearest point: 0.924
  grid points 0-2 km from a measurement: 145 points, mean standard deviation 0.59 days
  grid points 2-4 km from a measurement: 252 points, mean standard deviation 0.77 days
  grid points 4-6 km from a measurement: 173 points, mean standard deviation 0.87 days
  grid points 6-10 km from a measurement:  54 points, mean standard deviation 0.97 days
mean standard deviation within 8 km of an edge: 0.779 | in the interior: 0.770
```

The kriging standard deviation is almost an increasing function of the distance to the nearest measurement (correlation of 0.92): from 0.59 days within 2 km of a measurement to 0.97 days between 6 and 10 km. No **edge effect** appears here (0.78 days near the edges versus 0.77 in the interior): with 200 points spread uniformly over the square, the edges are covered as well as the center. It would show up with a sparser sample, or one concentrated in the center, where the points on the edge would have neighbors on one side only.

### 9.3.6 Evaluating honestly: cross-validation

Comparing with the true field is possible only on simulated data. In a real study, we evaluate by **cross-validation**: we set aside part of the measurements, predict them with the rest, and compare. Our file contains a `fold` column (five folds of 40 points). To be honest, we must **refit the variogram for each fold, on the training data only**: otherwise the variogram would have "seen" the points to be predicted.

```python hide-code
folds = deliv["fold"].to_numpy()
pred_cv = {"mean": np.empty(len(z)), "IDW": np.empty(len(z)), "kriging": np.empty(len(z))}
sig_cv = np.empty(len(z))
for k in range(5):
    tr, te = folds != k, folds == k
    emp_k = empirical_variogram(coords[tr], z[tr])
    p_k, _ = fit_variogram(emp_k, gamma_exp)                      # variogram refitted on the training data
    pk, vk, _ = ordinary_kriging(coords[tr], z[tr], coords[te], gamma_exp, p_k)
    pred_cv["kriging"][te] = pk
    sig_cv[te] = np.sqrt(vk)
    pred_cv["IDW"][te] = idw(coords[tr], z[tr], coords[te])
    pred_cv["mean"][te] = z[tr].mean()

tab = pd.DataFrame({name: {"RMSE (days)": rmse(p, z), "mean bias": float(np.mean(p - z))} for name, p in pred_cv.items()}).T
print(tab.round(3).to_string())
std_res = (z - pred_cv["kriging"]) / sig_cv
covered = np.mean(np.abs(z - pred_cv["kriging"]) <= 1.96 * sig_cv)
print(f"\nstandardized kriging residuals: mean = {std_res.mean():.3f}, variance = {std_res.var(ddof=1):.3f}  (target: 0 and 1)")
print(f"coverage of the 95% kriging intervals: {covered:.3f}")
```
<!--output-->
```text
         RMSE (days)  mean bias
mean           1.097      0.000
IDW            0.994      0.040
kriging        0.969      0.023

standardized kriging residuals: mean = -0.021, variance = 1.710  (target: 0 and 1)
coverage of the 95% kriging intervals: 0.895
```

Three readings. **(1)** The three methods are compared on **the same** 200 predictions: kriging has the smallest error (0.969 days), ahead of IDW (0.994), which is itself better than the global mean (1.097). The advantage of kriging over IDW is slim (2.5%): on this dataset, the quality of the point predictions does not clearly separate the two. **(2)** Kriging also provides an **error standard deviation**. We check it with the *standardized* residuals $(z-\hat z)/\sigma_K$, which should have a mean close to 0 and a variance close to 1 if the error bars are well calibrated, and with the **coverage** of the intervals $\hat z\pm1.96\,\sigma_K$. The mean of the standardized residuals is indeed close to 0 (−0.02), but their **variance is 1.71** and the coverage is only 89.5% instead of 95%. **(3)** So the error bars are **too optimistic**: too narrow by a factor of $\sqrt{1.71}\approx1.3$. The cause is the one we saw when fitting: a variogram estimated with too small a nugget (0.04 instead of 0.4) claims a prediction more precise than it really is. Kriging gives **good predictions** even with an approximate variogram, but its **error bars** inherit all the uncertainty of the variogram.

> 💡 **A remark on the error measure.** Our target in this validation is the **noisy measurement** $Z$ (what we would observe), which contains the nugget. Part of the error is therefore irreducible, however good the model: even perfect kriging cannot predict measurement noise. This is why the cross-validation RMSE is higher than the one computed above against the noise-free field.

**An alternative without a variogram: spline smoothing.** We can also predict the delivery time as a smooth function $f(x,y)$ of the coordinates, with a **thin plate spline**, as `mgcv` does in R (the generalized additive model of section 2.5 of this volume). The same cross-validation protocol, with the same folds, was applied to a spline (the R code is in the workbook, application 9.4):

```r hide
library(mgcv)
d <- read.csv("data/ch09-deliveries.csv")
pred <- numeric(nrow(d))
for (k in 0:4) {
  tr <- d[d$fold != k, ]
  te <- d[d$fold == k, ]
  g <- gam(delivery_days ~ s(x, y, k = 60), data = tr, method = "REML")
  pred[d$fold == k] <- predict(g, newdata = te)
}
cat("Cross-validation RMSE (thin plate spline, mgcv):", round(sqrt(mean((d$delivery_days - pred)^2)), 3), "\n")
cat("mean bias:", round(mean(pred - d$delivery_days), 3), "\n")
```
<!--output-->
```text
Loading required package: nlme
This is mgcv 1.9-1. For overview type 'help("mgcv-package")'.
Cross-validation RMSE (thin plate spline, mgcv): 0.974 
mean bias: 0.009 
```

The spline has an error of 0.974 days, almost identical to that of kriging (0.969), which is no surprise: both are **linear smoothers** of the same type, and kriging with an exponential variogram has a similar interpretation. The specific advantages of kriging are (1) an **explicit model of the dependence** (nugget and range, which can be interpreted), and (2) built-in **prediction variances** (the spline provides them too, through its standard errors, under other assumptions).

### 9.3.7 The limits: trend, anisotropy, extrapolation

**If the mean is not constant.** The variogram assumes a stationary process. If the mean varies over space (a **trend**: for example, delivery times increase with the distance from the warehouse), the empirical variogram **keeps rising without ever leveling off**, because distant pairs also differ in their mean level. Let us illustrate this by adding to the delivery times a linear trend of $0.04$ days per km toward the east, then removing it by regression before computing the variogram.

```python hide-code
z_trend = z + 0.04 * coords[:, 0]                                 # added trend: +0.04 days/km toward the east
X = np.column_stack([np.ones(len(z)), coords])
beta = np.linalg.lstsq(X, z_trend, rcond=None)[0]
z_res = z_trend - X @ beta                                        # residuals of the regression on (x, y)
e_trend = empirical_variogram(coords, z_trend, width=5.0, hmax=70.0)
e_res = empirical_variogram(coords, z_res, width=5.0, hmax=70.0)
e_ref = empirical_variogram(coords, z, width=5.0, hmax=70.0)
print("trend estimated by regression: ", beta.round(3), "(constant, slope in x, slope in y)")
print(pd.DataFrame({"h": e_ref["h"].round(1), "no_trend": e_ref["gamma"], "with_trend": e_trend["gamma"],
                    "trend_removed": e_res["gamma"]}).round(2).iloc[[1, 3, 5, 7, 9, 11, 13]].to_string(index=False))
```
<!--output-->
```text
trend estimated by regression:  [ 4.325e+00  4.200e-02 -3.000e-03] (constant, slope in x, slope in y)
   h  no_trend  with_trend  trend_removed
 7.8      0.78        0.84           0.78
17.6      1.27        1.41           1.27
27.5      1.19        1.50           1.19
37.5      1.21        1.79           1.22
47.4      1.43        2.36           1.42
57.4      1.35        2.64           1.35
67.4      1.21        3.29           1.19
```

**If the phenomenon depends on direction** (*anisotropy*): a delivery time may vary faster along a main road than across it. We detect this by computing **directional** variograms (keeping only the pairs oriented in a given direction, within an angular tolerance). If they differ, a single variogram is not suitable.

```python hide
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))
ax1.plot(e_ref["h"], e_ref["gamma"], "o-", color=AQUA, label="no trend")
ax1.plot(e_trend["h"], e_trend["gamma"], "o-", color=RED, label="with a linear trend left in")
ax1.plot(e_res["h"], e_res["gamma"], "o-", color=BLUE, label="trend removed by regression")
ax1.set_xlabel("distance h (km)"); ax1.set_ylabel("semivariance (days²)"); ax1.set_title("A trend makes the variogram keep rising")
ax1.legend(frameon=False, fontsize=8, loc="upper left")
for angle, color, name in [(0, ORANGE, "east-west (0°)"), (90, VIOLET, "north-south (90°)")]:
    e_dir = empirical_variogram(coords, z, width=7.5, hmax=45.0, angle=angle, tol=22.5)
    ax2.plot(e_dir["h"], e_dir["gamma"], "o-", color=color, label=name)
e_om = empirical_variogram(coords, z, width=7.5, hmax=45.0)
ax2.plot(e_om["h"], e_om["gamma"], "--", color="#444444", label="all directions")
ax2.set_xlabel("distance h (km)"); ax2.set_ylabel("semivariance (days²)"); ax2.set_title("Directional variograms")
ax2.legend(frameon=False, fontsize=8, loc="lower right")
plt.tight_layout()
plt.savefig("figures/ch09-variogram-limits.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Left: variogram of the delivery times without a trend (green, almost hidden under the blue), with an added linear trend (red, which does not level off), and after removing the trend by regression (blue). Right: east-west and north-south directional variograms, compared with the variogram for all directions combined.](figures/ch09-variogram-limits.png)

On the left, the trend left in the data pushes the variogram far above the sill (from 0.84 to 3.29 between 8 and 67 km), whereas removing the trend by regression gives back a curve almost identical to the one without a trend. The regression also recovers the added trend: a slope of 0.042 days per km toward the east, for a true value of 0.04, and an almost zero slope (−0.003) toward the north. On the right, the two directions **do not overlap**: the north-south curve lies above the east-west curve at every distance. Should we see **anisotropy** in this? With real data, we cannot tell right away: directional variograms are computed on narrow angular sectors, hence on **fewer pairs**, and they are noisy. The right approach is to **calibrate** what chance alone produces. Let us summarize the gap by an average ratio $\gamma_{\text{N-S}}/\gamma_{\text{E-W}}$ over the distance bins, then compute the same ratio on 60 simulated **isotropic** datasets (the same process, 60 other seeds).

```python hide-code
def ratio_ns_ew(c, zz):
    ns_ = empirical_variogram(c, zz, width=7.5, hmax=45.0, angle=90, tol=22.5)["gamma"].to_numpy()
    ew_ = empirical_variogram(c, zz, width=7.5, hmax=45.0, angle=0, tol=22.5)["gamma"].to_numpy()
    m_ = min(len(ns_), len(ew_))
    return float(np.mean(ns_[:m_] / ew_[:m_]))

r_obs = ratio_ns_ew(coords, z)
r_sim = []
for s_ in range(100, 160):
    d_s, _ = deliveries(seed=s_)
    r_sim.append(ratio_ns_ew(d_s[["x", "y"]].to_numpy(), d_s["delivery_days"].to_numpy()))
r_sim = np.array(r_sim)
print(f"observed N-S / E-W ratio: {r_obs:.3f}")
print(f"ratio on 60 isotropic datasets: median {np.median(r_sim):.3f}, 10th-90th percentiles {np.percentile(r_sim, 10):.3f} - {np.percentile(r_sim, 90):.3f}")
print(f"share of isotropic datasets with a ratio at least as large: {np.mean(r_sim >= r_obs):.3f}")
```
<!--output-->
```text
observed N-S / E-W ratio: 1.243
ratio on 60 isotropic datasets: median 1.020, 10th-90th percentiles 0.908 - 1.167
share of isotropic datasets with a ratio at least as large: 0.050
```

The observed ratio (1.24) is in the upper tail of what chance produces under isotropy (median 1.02; 80% of the datasets between 0.91 and 1.17): about 5% of the isotropic datasets reach or exceed it. So this is a **borderline** case: too marked to be ordinary, not marked enough to conclude. Here we *know*, by construction, that the field is isotropic: the observed gap is an accident of this draw. With real data we would have hesitated, and the cautious answer would be to compare models with and without anisotropy (for example by cross-validation) rather than trust a chart.

> ⚠️ **Four warnings.**
> 1. **Stationarity.** If there is a trend, you must model it (universal kriging: trend by regression and kriged residual) or remove it. Removing a trend by ordinary regression can slightly underestimate the semivariance at large distances (here, the curve of the residuals almost coincides with that of the process without a trend).
> 2. **Anisotropy.** Check it on directional variograms before assuming that a single range is suitable.
> 3. **Extrapolation.** Kriging is an **interpolator**: far from any measurement, or outside the envelope of the measured points, the prediction returns to the mean and the variance rises toward the sill (we have just seen the standard deviation grow with the distance to the nearest measurement). Do not promise a delivery time in an area that no measurement surrounds.
> 4. **Variogram estimated, not known.** The kriging variance assumes that the variogram is **known**. As we saw in the experiment with 30 seeds, it is in fact estimated with great uncertainty: the kriging standard deviation is therefore rather optimistic, which the cross-validation of 9.3.6 confirmed (variance of the standardized residuals of 1.71 instead of 1).

> ✅ **Key takeaways.**
> - The **semivariogram** $\gamma(h)=\frac12\mathbb E[(Z(s+h)-Z(s))^2]$ describes how resemblance fades with distance; for a process with finite variance, $\gamma(h)=C(0)-C(h)$. Its parameters: **nugget** (noise and micro-variations), **sill** (total variance), **range** (decorrelation distance).
> - We estimate $\gamma$ by distance bins (the **empirical variogram**, with the number of pairs), then **fit a valid model** (spherical, exponential, Gaussian) by weighted least squares. The nugget and the range are imprecise, even with 200 points.
> - **Ordinary kriging** is the best linear unbiased predictor: we solve $\begin{pmatrix}\Gamma&\mathbf 1\\\mathbf 1^\top&0\end{pmatrix}\binom{\lambda}{m}=\binom{\gamma_0}{1}$, the prediction is $\lambda^\top z$ and the variance $\lambda^\top\gamma_0+m$.
> - We **validate** it by cross-validation, *refitting the variogram for each fold*, and check the error bars with the standardized residuals and the coverage.
> - Limits: **stationarity** (trend), **anisotropy**, **extrapolation**, and a variogram that is an estimate, not a truth.

> 📒 **Practice.** Workbook, chapter 9: applications 9.4 and 9.5, exercises 9.5, 9.6 and 9.11.
