## 1.7 ➕ Going further: mixed-effects and hierarchical models

> 🧭 **Optional section.** It is for anyone who works with **grouped** data (customers within cities, pupils within classes, repeated measurements on the same people). It prepares the Bayesian hierarchical models of chapter 6.

> 💡 **Intuition.** Ordinary regression assumes that the observations are **independent** (assumption H4 of 1.1.2). But the 20 orders collected at the **same pickup point** resemble one another: they share the same staff, the same location, the same atmosphere. Treating them as 20 independent observations amounts to counting twenty times a piece of information that exists only once: we believe we are more certain than we are. The **mixed model** explicitly recognizes that each group has its own "personality" (its own baseline level) and models it as a **random effect**, drawn from a common distribution. Each group is thus both **different** from the others and **linked** to them.

### 1.7.1 A grouped dataset: the pickup points

The shop delivers in part through **30 pickup points** (partner stores where customers come to collect their parcels). For each order collected, we have the **delivery time** (from 1 to 10 days) and the **satisfaction rating** (out of 20). The pickup points have very uneven sizes (some received 4 orders, others nearly 60), and some are in an **urban** area. The data are simulated (fixed seed) from a model that we know, as usual:

$$\text{rating}_{ij}=12+1.2\,\text{urban}_j+u_{0j}+(-0.7+u_{1j})(\text{days}_{ij}-5)+\varepsilon_{ij},$$

where $i$ numbers the orders of pickup point $j$, $u_{0j}\sim\mathcal N(0,1.6^2)$ is the **pickup point's own baseline level** ("some pickup points get more generous ratings"), $u_{1j}\sim\mathcal N(0,0.3^2)$ is that pickup point's **own sensitivity to delay**, and $\varepsilon_{ij}\sim\mathcal N(0,1.8^2)$ is the noise.

```python hide
import warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, VIOLET, INK, MUTED, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#0b0b0b", "#898781", "#e34948"
STYLE = {"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e1e0d9",
         "grid.linewidth": 0.6, "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb",
         "savefig.facecolor": "#fcfcfb", "font.size": 10, "axes.edgecolor": "#c3c2b7"}
plt.rcParams.update(STYLE)

# Simulation of the 30 pickup points (fixed seed)
rng = np.random.default_rng(41)
J = 30
sizes = np.clip(np.round(rng.lognormal(np.log(12), 0.8, J)), 3, 60).astype(int)      # orders per pickup point (very uneven)
urban = (rng.random(J) < 0.5).astype(int)
u0 = rng.normal(0, 1.6, J)                                                           # true baseline level of each pickup point
u1 = rng.normal(0, 0.3, J)                                                           # true sensitivity to delay of each pickup point
rows = []
for j in range(J):
    days = rng.integers(1, 11, sizes[j])
    rating = 12 + 1.2 * urban[j] + u0[j] + (-0.7 + u1[j]) * (days - 5) + rng.normal(0, 1.8, sizes[j])
    for d, y in zip(days, rating):
        rows.append((f"P{j + 1:02d}", urban[j], int(d), round(float(y), 2)))
rel = pd.DataFrame(rows, columns=["pickup_point", "urban", "delivery_days", "rating"])
rel.to_csv("data/ch01-pickup-points.csv", index=False)     # file supplied with the book (also read by R below)
rel["dc"] = rel["delivery_days"] - 5                        # centered delivery time: 0 = delivery in 5 days
print(rel.shape, "| pickup points:", rel["pickup_point"].nunique(), "| urban pickup points:", int(urban.sum()))
print("orders per pickup point: min =", sizes.min(), "| median =", int(np.median(sizes)), "| max =", sizes.max())
print("REALIZED standard deviation of the 30 true baseline levels u0:", round(u0.std(ddof=1), 2), "(the distribution they are drawn from has a standard deviation of 1.6)")
print(rel.head(5).to_string(index=False))
```
<!--output-->
```text
(484, 5) | pickup points: 30 | urban pickup points: 14
orders per pickup point: min = 4 | median = 11 | max = 58
REALIZED standard deviation of the 30 true baseline levels u0: 1.31 (the distribution they are drawn from has a standard deviation of 1.6)
pickup_point  urban  delivery_days  rating  dc
         P01      0              6   12.57   1
         P01      0              4   11.23  -1
         P01      0              8    4.98   3
         P01      0             10    7.56   5
         P02      1              6    9.91   1
```

One important fact already. The 30 baseline levels $u_{0j}$ were **drawn** from a distribution with standard deviation 1.6, but with only 30 pickup points, their **realized** standard deviation is only 1.31. With few groups, the variance components are **poorly known**: we will come back to this.

### 1.7.2 Three ways to treat the groups

To estimate the baseline level of each pickup point, three strategies are open to us:

1. **Complete pooling**: we ignore the groups (ordinary regression on the 484 orders). We assume that all the pickup points are identical.
2. **No pooling**: we estimate each pickup point **separately** (one dummy per pickup point). We assume that they have nothing in common.
3. **Partial pooling**: the **mixed model**. Each pickup point has its own level, but these levels are assumed to be drawn from the same distribution: the information from one pickup point **helps** to estimate the others.

Let us start with the first two, and look at the consequences for the standard errors. Ordinary regression (groups ignored) gives a delivery time coefficient of −0.721 (standard error 0.039) and an "urban" effect of 0.482, with a standard error of 0.224 (interval from 0.04 to 0.92). With one dummy per pickup point, the delivery time coefficient is −0.703 (standard error 0.034), but the "urban" effect can no longer be estimated (it is confounded with the pickup point dummies).

```python hide
m_pooled = smf.ols("rating ~ dc + urban", data=rel).fit()                           # ignores the groups
m_separate = smf.ols("rating ~ dc + C(pickup_point)", data=rel).fit()                # one dummy per pickup point (urban is absorbed by them)
print("Complete pooling (OLS, groups ignored):")
print(pd.DataFrame({"coef": m_pooled.params, "std err": m_pooled.bse, "CI low": m_pooled.conf_int()[0], "CI high": m_pooled.conf_int()[1]}).round(3).to_string())
print(f"\nresidual: s = {np.sqrt(m_pooled.scale):.2f}")
print("\nNo pooling: the \"urban\" effect can no longer be estimated (it is confounded with the pickup point dummies).")
print(f"delivery time coefficient with pickup point dummies: {m_separate.params['dc']:.3f} (standard error {m_separate.bse['dc']:.3f})")
```
<!--output-->
```text
Complete pooling (OLS, groups ignored):
             coef  std err  CI low  CI high
Intercept  12.644    0.152  12.345   12.943
dc         -0.721    0.039  -0.796   -0.645
urban       0.482    0.224   0.043    0.922

residual: s = 2.44

No pooling: the "urban" effect can no longer be estimated (it is confounded with the pickup point dummies).
delivery time coefficient with pickup point dummies: -0.703 (standard error 0.034)
```

> ⚠️ **The problem with complete pooling.** The p-values and intervals of this first model assume 484 **independent** observations. But they are grouped into 30 pickup points. For a variable that only varies **between** pickup points (such as `urban`), the information comes from only 30 units, not 484: complete pooling **severely underestimates** its uncertainty. We demonstrate this by simulation below (1.7.6).

**No pooling** has the opposite drawback: it cannot estimate the effect of a group-level variable (`urban`), and it estimates the level of a small pickup point (4 orders) very badly: the estimate is too noisy.

### 1.7.3 The random-intercept model

The **random-intercept mixed model** is written

$$y_{ij}=\mathbf x_{ij}^\top\boldsymbol\beta+u_{j}+\varepsilon_{ij},\qquad u_j\sim\mathcal N(0,\tau^2),\quad\varepsilon_{ij}\sim\mathcal N(0,\sigma^2),$$

where the $u_j$ and the $\varepsilon_{ij}$ are independent. The $\boldsymbol\beta$ are the **fixed effects** (common to all), the $u_j$ are **random effects**. There are two variance parameters: $\tau^2$ (variance **between** pickup points) and $\sigma^2$ (variance **within** a pickup point).

> 📐 **What this implies for the observations.** For two orders $i\ne i'$ from the **same** pickup point, $\operatorname{Cov}(y_{ij},y_{i'j})=\operatorname{Var}(u_j)=\tau^2$: they are **correlated**, with a correlation
> $$\rho=\frac{\tau^2}{\tau^2+\sigma^2}\qquad\text{(intraclass correlation coefficient, ICC).}$$
> For two orders from different pickup points, the covariance is zero. The vector of the $n_j$ orders of a pickup point therefore has the covariance matrix $\mathbf V_j=\sigma^2\mathbf I+\tau^2\mathbf 1\mathbf 1^\top$ ("compound symmetry"). Consequently, the **variance of the mean** of $n_j$ orders is $\tau^2+\sigma^2/n_j$, not $\sigma^2/n_j$: *there is a floor*, $\tau^2$, below which we can never go by adding orders within the same pickup point. The **effective sample size** of a group of $m$ orders is $m/(1+(m-1)\rho)$ (the denominator is the "design effect").

**The ICC answers the question "do the groups matter?".** Let us compare two situations. First, a case where the answer is **no**: the shop's customers live in six **cities**. Does the order value depend on the city, beyond age and channel?

```python hide
customers = pd.read_csv("data/customers.csv")
cl = customers[customers["orders_per_year"] > 0].copy().reset_index(drop=True)
cl["channel"] = pd.Categorical(cl["acquisition_channel"], categories=["Shop", "Website", "Social"])
cl["a"] = cl["age"] - 36
cl["log_order"] = np.log(cl["average_order"])
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    m_city = smf.mixedlm("log_order ~ a + C(channel)", cl, groups=cl["city"]).fit(reml=True)
tau2_v, sigma2_v = m_city.cov_re.iloc[0, 0], m_city.scale
print(f"customers grouped by city: between-city variance tau² = {tau2_v:.5f} | residual variance sigma² = {sigma2_v:.4f}")
print(f"ICC = tau²/(tau² + sigma²) = {tau2_v / (tau2_v + sigma2_v):.4f}")
```
<!--output-->
```text
customers grouped by city: between-city variance tau² = 0.00000 | residual variance sigma² = 0.1373
ICC = tau²/(tau² + sigma²) = 0.0000
```

The ICC is estimated at **0** (the between-city variance is estimated on the boundary of the parameter space: exactly 0): once age and channel are taken into account, the city explains nothing about the order value. The mixed model would have been superfluous here, and our analyses in the previous sections (with no city effect) were legitimate. Remember that **grouping does not always imply dependence**: the mixed model is a tool to use when the ICC is substantial.

For the pickup points, the situation is quite different. A random-intercept mixed model is fitted in one line with `statsmodels` (`groups` names the grouping variable):

```python
m_ri = smf.mixedlm("rating ~ dc + urban", rel, groups=rel["pickup_point"]).fit(reml=True)
print(m_ri.summary().tables[1])
```
<!--output-->
```text
            Coef. Std.Err.        z  P>|z|  [0.025  0.975]
Intercept  12.489    0.364   34.284  0.000  11.775  13.202
dc         -0.710    0.034  -21.047  0.000  -0.776  -0.644
urban       0.377    0.534    0.705  0.481  -0.671   1.424
Group Var   1.711    0.280                                
```

```python hide
tau2, sigma2 = m_ri.cov_re.iloc[0, 0], m_ri.scale
print(f"variance between pickup points tau² = {tau2:.3f} (standard deviation {np.sqrt(tau2):.2f}) | residual variance sigma² = {sigma2:.3f} (standard deviation {np.sqrt(sigma2):.2f})")
print(f"ICC = {tau2 / (tau2 + sigma2):.3f}: about {100 * tau2 / (tau2 + sigma2):.0f}% of the variance of the ratings (after the effect of delivery time and type of pickup point) is due to the pickup point")
```
<!--output-->
```text
variance between pickup points tau² = 1.711 (standard deviation 1.31) | residual variance sigma² = 4.350 (standard deviation 2.09)
ICC = 0.282: about 28% of the variance of the ratings (after the effect of delivery time and type of pickup point) is due to the pickup point
```

The `Group Var` line gives $\hat\tau^2=1.711$; with a residual variance $\hat\sigma^2=4.350$, the ICC is $1.711/(1.711+4.350)\approx0.282$. More than a quarter (28%) of the residual variance of the ratings lies **between pickup points**: two orders from the same pickup point are correlated (correlation ≈ 0.28). With 16 orders per pickup point on average, the **design effect** is considerable: $1+(m-1)\rho\approx1+15\times0.28\approx5.2$. For a variable that only varies between pickup points, the 484 orders **are worth about 484/5.2 ≈ 93 independent observations**.

Look at the result for `urban`: its standard error is 0.534 with the mixed model, against 0.224 for the ordinary regression of 1.7.2, that is **2.4 times more**. The ordinary confidence interval (from 0.04 to 0.92) **excludes** zero and suggests a "significant" effect; the mixed one (from −0.67 to 1.42) **does not exclude it**. This is the design effect in action: about the type of pickup point, the 484 orders only carry the information of 30 pickup points.

**How is this model estimated? The REML method.** The variance of $\hat{\boldsymbol\beta}$ depends on $\mathbf V=\operatorname{diag}(\mathbf V_j)$, which depends on $\tau^2$ and $\sigma^2$, both unknown. Given $\mathbf V$, the estimator of the fixed effects is that of **generalized least squares** (which weights each observation according to its reliability)

$$\hat{\boldsymbol\beta}=\big(\mathbf X^\top\mathbf V^{-1}\mathbf X\big)^{-1}\mathbf X^\top\mathbf V^{-1}\mathbf y .$$

The variance parameters are estimated by maximum likelihood, but the "classical" version **underestimates** the variances (like dividing by $n$ instead of $n-p$, 1.1.5): the **restricted likelihood (REML)** is preferred. It maximizes the likelihood of the **residuals** (the combinations of the data that do not depend on the fixed effects) and corrects this bias. `statsmodels` (`reml=True`, the default) and R (`lme4`) use REML.

### 1.7.4 Partial pooling: shrinkage

The great appeal of the mixed model is what it does with the **group levels**. Once the fixed effects are estimated, we predict the random effect $u_j$ of each pickup point with the **best linear unbiased predictor (BLUP)**.

> 📐 **The BLUP is a shrunken mean.** Let $\bar r_j$ be the mean, for pickup point $j$, of the "fixed" residuals $r_{ij}=y_{ij}-\mathbf x_{ij}^\top\hat{\boldsymbol\beta}$ (this is the "no pooling" estimate of the pickup point's baseline level). The BLUP is
> $$\hat u_j=\underbrace{\frac{\tau^2}{\tau^2+\sigma^2/n_j}}_{B_j\in(0,1)}\ \bar r_j .$$
> *Proof.* For a group of $n_j$ observations, $\mathbf V_j=\sigma^2\mathbf I+\tau^2\mathbf 1\mathbf 1^\top$ satisfies $\mathbf V_j\mathbf 1=(\sigma^2+n_j\tau^2)\mathbf 1$, so $\mathbf V_j^{-1}\mathbf 1=\mathbf 1/(\sigma^2+n_j\tau^2)$. The BLUP is $\hat u_j=\tau^2\,\mathbf 1^\top\mathbf V_j^{-1}\mathbf r_j=\tau^2\,\dfrac{n_j\bar r_j}{\sigma^2+n_j\tau^2}=\dfrac{\tau^2}{\tau^2+\sigma^2/n_j}\,\bar r_j$. $\square$
>
> The factor $B_j$ is the **reliability** of the group mean. For a **large** group ($n_j\to\infty$), $B_j\to1$: we trust its mean. For a **small** group, $B_j$ is small: its mean is noisy, and we **pull it toward the overall mean** (0). It is a compromise between "this pickup point is unique" ($B_j=1$, no pooling) and "all pickup points are alike" ($B_j=0$, complete pooling).

The formula reproduces exactly the predictions of `statsmodels`. Let us now compare the two estimates with the **truth**, which we know here (the true $u_{0j}$): the root mean squared error (RMSE) is 0.900 with no pooling and 0.765 with partial pooling; for the ten pickup points with 8 orders or fewer, 1.273 against 1.031.

```python hide
beta_ri = m_ri.fe_params
rel["r"] = rel["rating"] - (beta_ri["Intercept"] + beta_ri["dc"] * rel["dc"] + beta_ri["urban"] * rel["urban"])      # "fixed" residuals
groups = rel.groupby("pickup_point")["r"].agg(["mean", "size"]).rename(columns={"mean": "r_bar", "size": "n_j"})
groups["B"] = tau2 / (tau2 + sigma2 / groups["n_j"])
groups["u_formula"] = groups["B"] * groups["r_bar"]
groups["u_statsmodels"] = [m_ri.random_effects[g]["Group"] for g in groups.index]
groups["u_true"] = u0
print("BLUP formula = statsmodels:", np.allclose(groups["u_formula"], groups["u_statsmodels"]))
print(groups.sort_values("n_j").iloc[[0, 1, 2, 14, 27, 28, 29]].round(3).to_string())
error_none = np.sqrt(np.mean((groups["r_bar"] - groups["u_true"])**2))
error_part = np.sqrt(np.mean((groups["u_statsmodels"] - groups["u_true"])**2))
print(f"\nRMSE with respect to the true levels u0:  no pooling = {error_none:.3f} | partial pooling = {error_part:.3f}")
small = groups["n_j"] <= 8
print(f"  for the {small.sum()} small pickup points (8 orders or fewer):   no pooling = {np.sqrt(np.mean((groups.loc[small, 'r_bar'] - groups.loc[small, 'u_true'])**2)):.3f} | partial = {np.sqrt(np.mean((groups.loc[small, 'u_statsmodels'] - groups.loc[small, 'u_true'])**2)):.3f}")
```
<!--output-->
```text
BLUP formula = statsmodels: True
              r_bar  n_j      B  u_formula  u_statsmodels  u_true
pickup_point                                                     
P01          -1.983    4  0.611     -1.213         -1.213  -0.937
P05           0.997    4  0.611      0.610          0.610  -0.683
P10          -2.442    4  0.611     -1.493         -1.493   0.413
P19          -0.426   11  0.812     -0.346         -0.346   0.624
P12          -0.644   31  0.924     -0.595         -0.595  -0.548
P16           1.386   56  0.957      1.326          1.326   1.867
P29           1.257   58  0.958      1.204          1.204   0.725

RMSE with respect to the true levels u0:  no pooling = 0.900 | partial pooling = 0.765
  for the 10 small pickup points (8 orders or fewer):   no pooling = 1.273 | partial = 1.031
```

The error with respect to the **true** levels is therefore lower with partial pooling, and the gain is **clearest for the small pickup points**, whose individual estimates were the noisiest. Let us see the mechanism on a plot: for each pickup point (sorted by size), we link its "no pooling" estimate to its shrunken estimate.

```python hide
ranked = groups.sort_values("n_j").reset_index()
fig, ax = plt.subplots(figsize=(8.8, 4.8))
x = np.arange(len(ranked))
for i, row in ranked.iterrows():
    ax.plot([i, i], [row["r_bar"], row["u_statsmodels"]], color=MUTED, lw=1.2, zorder=1)
ax.scatter(x, ranked["r_bar"], facecolors="none", edgecolors=ORANGE, s=45, lw=1.6, zorder=3, label="no pooling (mean of the pickup point)")
ax.scatter(x, ranked["u_statsmodels"], color=BLUE, s=32, zorder=4, label="partial pooling (BLUP)")
ax.scatter(x, ranked["u_true"], marker="_", color=INK, s=130, lw=2, zorder=5, label="truth (known because simulated)")
ax.axhline(0, color=MUTED, lw=1)
ax.set_xticks(x); ax.set_xticklabels(ranked["n_j"], fontsize=7.5)
ax.set_xlabel("number of orders of the pickup point (sorted from smallest to largest)")
ax.set_ylabel("baseline level (deviation from the mean, in points)")
ax.set_ylim(-3.3, 3.8)                                    # room at the top for the legend
ax.legend(frameon=False, loc="upper left", fontsize=8.5)
plt.savefig("figures/ch01-shrinkage.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Baseline level of each of the 30 pickup points, sorted by number of orders. The orange circles are the means of each pickup point, the blue dots their versions shrunken by the mixed model, the black dashes the truth. The gray segments link the two estimates. The shrinkage is strong for small pickup points (left) and weak for large ones (right).](figures/ch01-shrinkage.png)

The picture tells the central idea. On the left, the **small** pickup points (4 to 8 orders): their raw mean (orange circle) is highly variable, sometimes extreme; the model **pulls it clearly toward 0** (blue dot), which often brings it closer to the truth (black dash). On the right, the **large** pickup points: the raw estimate is already reliable and the shrinkage is weak. This principle, **"borrowing strength from the other groups"**, is one of the most powerful in modern statistics: we will meet it again in the Bayesian framework (chapter 6, with the *prior* $u_j\sim\mathcal N(0,\tau^2)$).

### 1.7.5 Random slopes: each pickup point has its own sensitivity to delay

So far, all the pickup points share the same slope (−0.7 point per extra day, on average). But the real data were produced with a **slope specific to each pickup point** ($u_{1j}$). We include it as a **random slope**: $y_{ij}=\beta_0+\beta_1x_{ij}+\dots+u_{0j}+u_{1j}x_{ij}+\varepsilon_{ij}$, where the pair $(u_{0j},u_{1j})$ is drawn from a bivariate normal distribution with covariance matrix $\mathbf G$.

```python hide
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    m_rs = smf.mixedlm("rating ~ dc + urban", rel, groups=rel["pickup_point"], re_formula="~dc").fit(reml=True, method="lbfgs")
print("Converged:", m_rs.converged)
print(m_rs.summary().tables[1])
G = m_rs.cov_re
print(f"\nstandard deviation of the baseline levels: {np.sqrt(G.iloc[0, 0]):.3f} (true: 1.6) | standard deviation of the slopes: {np.sqrt(G.iloc[1, 1]):.3f} (true: 0.3)")
print(f"correlation baseline level / slope: {G.iloc[0, 1] / np.sqrt(G.iloc[0, 0] * G.iloc[1, 1]):.2f} (true: 0) | residual standard deviation: {np.sqrt(m_rs.scale):.3f} (true: 1.8)")
```
<!--output-->
```text
Converged: True
                 Coef. Std.Err.        z  P>|z|  [0.025  0.975]
Intercept       12.596    0.339   37.166  0.000  11.932  13.260
dc              -0.760    0.064  -11.806  0.000  -0.886  -0.634
urban            0.277    0.501    0.553  0.581  -0.705   1.259
Group Var        1.427    0.252                                
Group x dc Cov   0.072    0.044                                
dc Var           0.079    0.017                                

standard deviation of the baseline levels: 1.195 (true: 1.6) | standard deviation of the slopes: 0.281 (true: 0.3)
correlation baseline level / slope: 0.21 (true: 0) | residual standard deviation: 1.930 (true: 1.8)
```

The variance components are reasonably close to the true values, given the small number of pickup points: the standard deviation of the baseline levels is estimated at 1.19 (true: 1.6, but **realized**: 1.31, so the estimate matches what was actually drawn), that of the slopes at 0.28 (true: 0.3), the residual standard deviation at 1.93 (true: 1.8). The estimated level/slope correlation (0.21), when the true one is zero, is sampling noise (its error is large with 30 pickup points). Among the **fixed effects**, delivery time is well recovered: −0.76 point per day (true: −0.7, interval [−0.89, −0.63]). The "urban" effect, on the other hand, is estimated at 0.28 with a standard error of 0.50: **positive but very imprecise** (the true value, 1.2, is less than two standard errors away). With 30 pickup points, a group-level effect of this size simply cannot be measured precisely.

**Comparing the two models with a likelihood ratio test.** The model with a random intercept alone and the model with a random intercept and slope are nested. We compare their likelihoods. Since the two models have the **same fixed effects**, REML would also do; the cautious practice, which we follow, is to compare models fitted by **maximum likelihood** (ML), because REML likelihoods cannot be compared between models with different fixed effects.

```python hide
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    ml_ri = smf.mixedlm("rating ~ dc + urban", rel, groups=rel["pickup_point"]).fit(reml=False)      # default optimizer (see the remark below)
    ml_rs = smf.mixedlm("rating ~ dc + urban", rel, groups=rel["pickup_point"], re_formula="~dc").fit(reml=False, method="lbfgs")
LR = 2 * (ml_rs.llf - ml_ri.llf)
# Under H0, the variance of the slope is on the boundary of the parameter space (>= 0): limiting distribution = 50/50 mixture of chi²(1) and chi²(2)
p_val = 0.5 * stats.chi2.sf(LR, 1) + 0.5 * stats.chi2.sf(LR, 2)
print(f"log-likelihood (ML): random intercept = {ml_ri.llf:.2f} | random intercept + slope = {ml_rs.llf:.2f}")
print(f"LR = {LR:.2f} | p-value (chi² mixture) = {p_val:.2e}")
print(f"AIC: {-2 * ml_ri.llf + 2 * 5:.1f} (random intercept, 5 parameters) against {-2 * ml_rs.llf + 2 * 7:.1f} (intercept + slope, 7 parameters)")
```
<!--output-->
```text
log-likelihood (ML): random intercept = -1067.99 | random intercept + slope = -1047.41
LR = 41.15 | p-value (chi² mixture) = 6.50e-10
AIC: 2146.0 (random intercept, 5 parameters) against 2108.8 (intercept + slope, 7 parameters)
```

We find log-likelihoods of −1,067.99 (random intercept) and −1,047.41 (random intercept and slope), hence $\text{LR}=41.15$ and a p-value of $6.5\times10^{-10}$ ($\chi^2$ mixture): the random slope is very clearly justified; the AIC (2,108.8 against 2,146.0) reaches the same conclusion.

> ⚠️ **An optimization pitfall.** While we were preparing this block, the same line fitted with `method="lbfgs"` (the optimizer we had used for the random slope) returned an **infinite** log-likelihood for the random-intercept model, without the slightest error: the optimizer had converged to a degenerate solution (between-group variance equal to 0). With the default optimizer, or with `bfgs`, we get −1,067.99, the value that `lme4` also gives. **An optimizer can fail silently.** Always check that a fit is plausible (finite log-likelihood, reasonable variances) and, when in doubt, compare two optimizers or the result of `lme4`.

> ⚠️ **A testing pitfall.** Testing that a **variance** is zero ($H_0:\tau_1^2=0$) puts the null hypothesis **on the boundary** of the parameter space (a variance is $\ge0$): the distribution of the likelihood ratio is not a plain $\chi^2$ but a **mixture** of $\chi^2$ (here 50/50 between $\chi^2_1$ and $\chi^2_2$). Using a naive $\chi^2_2$ is **conservative** (p-value too large).

Let us now visualize the result: the lines of **each pickup point** (predicted with their random effects), around the average line.

```python hide
fig, ax = plt.subplots(figsize=(8.0, 4.8))
dd = np.arange(-4, 5.01, 1.0)
for j, g in enumerate(sorted(rel["pickup_point"].unique())):
    re = m_rs.random_effects[g]
    u_urb = urban[j]
    y_g = m_rs.fe_params["Intercept"] + m_rs.fe_params["urban"] * u_urb + re["Group"] + (m_rs.fe_params["dc"] + re["dc"]) * dd
    ax.plot(dd + 5, y_g, color=ORANGE if u_urb else AQUA, lw=0.9, alpha=0.55)
ax.plot(dd + 5, m_rs.fe_params["Intercept"] + m_rs.fe_params["dc"] * dd, color=INK, lw=3, label="average effect (fixed effects), non-urban pickup point")
ax.scatter(rel["delivery_days"], rel["rating"], s=6, color=MUTED, alpha=0.35)
ax.plot([], [], color=ORANGE, lw=1.4, label="urban pickup points"); ax.plot([], [], color=AQUA, lw=1.4, label="non-urban pickup points")
ax.set_xlabel("delivery time (days)"); ax.set_ylabel("satisfaction rating (out of 20)")
ax.legend(frameon=False, fontsize=8.5, loc="lower left")
ax.set_xlim(0.7, 10.3)
plt.savefig("figures/ch01-lines-by-pickup-point.png", dpi=200, bbox_inches="tight")
print("figure saved")
```
<!--output-->
```text
figure saved
```

![Regression lines specific to each pickup point (orange: urban, green: non-urban) around the average effect (black). The pickup points differ in their baseline level (vertical shift) and in their sensitivity to delay (slope).](figures/ch01-lines-by-pickup-point.png)

**The same results in R with `lme4`.** The `lme4` package is the reference for these models. An R block (visible in the chapter's source files) reads the file `data/ch01-pickup-points.csv` again and fits the same model; it gives exactly the same numbers as `statsmodels`: fixed effects 12.596, −0.760 and 0.277, standard deviations 1.195 (baseline level) and 0.281 (slope), correlation 0.21 and residual standard deviation 1.930.

```r hide
suppressMessages(library(lme4))
d <- read.csv("data/ch01-pickup-points.csv")
d$dc <- d$delivery_days - 5
m <- lmer(rating ~ dc + urban + (1 + dc | pickup_point), data = d)
print(round(fixef(m), 4))
print(VarCorr(m), digits = 4)
cat("REML log-likelihood:", round(as.numeric(logLik(m)), 3), "\n")
```
<!--output-->
```text
(Intercept)          dc       urban 
    12.5960     -0.7598      0.2769 
 Groups       Name        Std.Dev. Corr
 pickup_point (Intercept) 1.1948       
              dc          0.2812   0.21
 Residual                 1.9299       
REML log-likelihood: -1049.555 
```

### 1.7.6 Why ignoring the groups is dangerous: a simulation

Let us finish with the promised demonstration: what ignoring the group structure does to the reliability of the tests. We take the **same** pickup point sizes and the same variance between pickup points, but suppose that the type of pickup point (urban or not) has **no real effect**. A good test should then reject the hypothesis "no effect" in **5%** of cases. How often do the two methods actually reject it? We repeat 300 times.

```python hide
rng2 = np.random.default_rng(2024)
R = 300
rej_ols, rej_mixed, z_mixed, tau2_est = 0, 0, [], []
degenerate_lbfgs, degenerate_default = 0, 0
group = np.repeat(np.arange(J), sizes)
urb_obs = urban[group]
dc_obs = rel["dc"].to_numpy()
for r in range(R):
    u = rng2.normal(0, 1.6, J)
    y = 12 + u[group] - 0.7 * dc_obs + rng2.normal(0, 1.8, len(group))                   # NO effect of the type of pickup point
    d_sim = pd.DataFrame({"rating": y, "dc": dc_obs, "urban": urb_obs, "g": group})
    p_ols = sm.OLS(y, sm.add_constant(d_sim[["dc", "urban"]])).fit().pvalues["urban"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = smf.mixedlm("rating ~ dc + urban", d_sim, groups=d_sim["g"]).fit(reml=True)                # default optimizer
        if r < 60:                                                                                   # same fit with lbfgs, on 60 repetitions
            f2 = smf.mixedlm("rating ~ dc + urban", d_sim, groups=d_sim["g"]).fit(reml=True, method="lbfgs")
            degenerate_lbfgs += f2.cov_re.iloc[0, 0] < 1e-6
            degenerate_default += f.cov_re.iloc[0, 0] < 1e-6
    rej_ols += p_ols < 0.05
    rej_mixed += f.pvalues["urban"] < 0.05
    z_mixed.append(f.params["urban"] / f.bse["urban"])
    tau2_est.append(f.cov_re.iloc[0, 0])
print(f"when NO effect exists, share of tests \"significant at 5%\" on the urban variable, over {R} simulations:")
print(f"  ordinary regression (groups ignored): {rej_ols / R:.1%}")
print(f"  mixed model (random intercept)      : {rej_mixed / R:.1%}   | standard deviation of the z statistic: {np.std(z_mixed):.2f} (theory: 1)")
print(f"average estimated variance between pickup points: {np.mean(tau2_est):.2f} (true value: {1.6**2:.2f})")
print(f"over 60 repetitions, degenerate fits (estimated variance = 0): default optimizer = {degenerate_default}/60 | lbfgs = {degenerate_lbfgs}/60")
```
<!--output-->
```text
when NO effect exists, share of tests "significant at 5%" on the urban variable, over 300 simulations:
  ordinary regression (groups ignored): 55.3%
  mixed model (random intercept)      : 6.7%   | standard deviation of the z statistic: 1.04 (theory: 1)
average estimated variance between pickup points: 2.54 (true value: 2.56)
over 60 repetitions, degenerate fits (estimated variance = 0): default optimizer = 0/60 | lbfgs = 43/60
```

Ordinary regression, which ignores the grouping, declares a "significant" effect in **more than half** of the simulations (55.3%) although there is **no effect**: more than ten times the nominal rate of 5%. This is the direct consequence of the design effect: a **flood of false positives**. The mixed model stays close to the nominal level (6.7%, slightly above 5%, as expected: the Wald approximation is a little optimistic with only 30 groups); its $z$ statistic has a standard deviation close to 1, and its variance between pickup points is estimated without noticeable bias. This is why, as soon as the data are grouped, **ordinary standard errors cannot be trusted for group-level variables**.

The same simulation confirms the warning of 1.7.5: with the `lbfgs` optimizer, most fits of this rather simple model degenerate (43 out of 60: the variance between pickup points is estimated at 0, which distorts everything), whereas the default optimizer never does (0 out of 60). A result that looks plausible can be wrong: this is why we compared our results with those of `lme4`.

> ⚠️ **Precautions.**
> - **Few groups** (fewer than 5 to 10): the between-group variances are very poorly estimated, and the Wald approximations for the fixed effects are too optimistic. In that case, consider treating the group as a **fixed** effect (one dummy per group), or a Bayesian approach.
> - **Fixed or random effects?** Treating the groups as **random** makes sense if we want to generalize to other groups of the same population (the 30 pickup points are a sample of the possible pickup points) and if the groups are numerous. If the groups are **all** those that exist (the 6 cities) and few in number, fixed effects are enough.
> - **Convergence**: the optimization of these models is sometimes delicate (variances close to 0, correlations close to ±1). Try another optimizer (`method="bfgs"`, `"powell"`…), simplify the random structure, or compare with `lme4`.
> - **Interpretation**: the fixed effects are **average** effects in the population of groups; the random effects are **deviations** specific to each group.

> 📒 **Practice.** Workbook, chapter 1: application 1.12, exercise 1.12.

> ✅ **Key takeaways (1.7).**
> - **Grouped** observations (customers in the same city, orders from the same pickup point) are not always independent; ignoring this makes the **standard errors too small**, especially for group-level variables.
> - The **mixed model** adds **random effects**: $y_{ij}=\mathbf x_{ij}^\top\boldsymbol\beta+u_j+\varepsilon_{ij}$, $u_j\sim\mathcal N(0,\tau^2)$. The **ICC** $=\tau^2/(\tau^2+\sigma^2)$ measures the share of variance due to the groups (it was zero for the cities, substantial for the pickup points).
> - The random effects are predicted by **shrinkage**: $\hat u_j=\frac{\tau^2}{\tau^2+\sigma^2/n_j}\bar r_j$. Small groups are pulled more strongly toward the mean: this is **partial pooling**, which beats both "all the same" and "all different".
> - **Random slopes** can be added. Models are compared with a likelihood ratio test (**beware** of the limiting distribution on the boundary of the parameter space); estimation is done by **REML**.
> - `statsmodels.MixedLM` and `lme4` in R give the same results.
