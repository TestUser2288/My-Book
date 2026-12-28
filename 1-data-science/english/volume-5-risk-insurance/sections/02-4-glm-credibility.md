## 2.4 ➕ Going further: pricing GLMs and credibility theory

> 🧭 **Optional section.** It opens the hood of the GLM of section 2.2 (deviance, tests, shapes of the continuous variables, regularization), presents **credibility theory**, the actuary's historical tool for balancing *own data* and *prior information*, then compares the GLM with boosting. It assumes Volume II, chapter 2 (GLMs) and Volume III, chapter 2 (boosting).

### 2.4.1 Under the hood of the GLM: deviance and tests

A count GLM describes $E[N_i]=\mu_i=e_i\exp(x_i^\top\beta)$. We fit it by maximizing the likelihood, and we compare models by their **deviance**, which measures the distance to a perfect model (one parameter per observation):
$$D=2\sum_i\Bigl[N_i\ln\frac{N_i}{\hat\mu_i}-(N_i-\hat\mu_i)\Bigr]\qquad(\text{with } 0\ln0=0).$$
It is twice the difference of the log-likelihoods, and it is **the equivalent, for a Poisson model, of the residual sum of squares**. For three contracts with $N=(0,1,0)$ and $\hat\mu=(0.10,\,0.20,\,0.05)$: $D=2\bigl[0.10+(\ln5-0.8)+0.05\bigr]=1.919$.

> 📐 **Likelihood ratio test.** If the model $M_0$ (with $p_0$ parameters) is contained in the model $M_1$ (with $p_1>p_0$), then, under $M_0$, $D_0-D_1\sim\chi^2_{p_1-p_0}$ approximately: adding variables always lowers the deviance, and the test says whether the drop exceeds what chance would give. We use it to decide whether a variable (or a block of levels) deserves its place.

Let us build the model step by step on 2022–2023:

```python hide
formula0 = "n_claims ~ 1"
steps = [("overall rate", "n_claims ~ 1"),
         ("+ zone", "n_claims ~ C(zone, Treatment('Zone C'))"),
         ("+ age (7 classes)", "n_claims ~ C(zone, Treatment('Zone C')) + C(age_class, Treatment('40-49'))"),
         ("+ bonus-malus", "n_claims ~ C(zone, Treatment('Zone C')) + C(age_class, Treatment('40-49')) + bonus_malus"),
         ("+ power, use, fuel, vehicle age", formula)]
rows = []; prev = None
for name, fo in steps:
    m_ = smf.glm(fo, tr, family=sm.families.Poisson(), offset=np.log(tr["exposure"])).fit()
    k = len(m_.params)
    dd = np.nan if prev is None else prev[0] - m_.deviance
    pv = np.nan if prev is None else stats.chi2.sf(dd, k - prev[1])
    rows.append((name, k, m_.deviance, m_.aic, dd, pv)); prev = (m_.deviance, k)
tab_dev = pd.DataFrame(rows, columns=["model", "parameters", "deviance", "AIC", "drop in deviance", "p-value"]).set_index("model")
NUM("dev_null", tab_dev["deviance"].iloc[0]); NUM("dev_full", tab_dev["deviance"].iloc[-1])
NUM("lr_zone", tab_dev["drop in deviance"].iloc[1]); NUM("lr_age", tab_dev["drop in deviance"].iloc[2]); NUM("lr_bm", tab_dev["drop in deviance"].iloc[3])
NUM("lr_rest", tab_dev["drop in deviance"].iloc[4])
y_h = np.array([0, 1, 0]); mu_h = np.array([0.10, 0.20, 0.05])
NUM("h_dev", poisson_deviance(y_h, mu_h))
```
<!--output-->
```text
NUM dev_null 20633.546349184664
NUM dev_full 20256.1678628688
NUM lr_zone 78.74127192605738
NUM lr_age 207.62213337222056
NUM lr_bm 27.784434554319887
NUM lr_rest 63.230646463267476
NUM h_dev 1.9188758248682005
```

```python hide-code
shown = pd.DataFrame({"parameters": tab_dev["parameters"], "deviance": tab_dev["deviance"].map("{:.1f}".format), "AIC": tab_dev["AIC"].map("{:.1f}".format),
                      "drop in deviance": tab_dev["drop in deviance"].map(lambda v: "" if np.isnan(v) else f"{v:.1f}"),
                      "p-value": tab_dev["p-value"].map(lambda v: "" if np.isnan(v) else f"{v:.1e}")})
print(shown.to_string())
```
<!--output-->
```text
                                 parameters deviance      AIC drop in deviance  p-value
model                                                                                  
overall rate                              1  20633.5  27555.0                          
+ zone                                    6  20554.8  27486.2             78.7  1.5e-15
+ age (7 classes)                        12  20347.2  27290.6            207.6  4.5e-42
+ bonus-malus                            13  20319.4  27264.8             27.8  1.4e-07
+ power, use, fuel, vehicle age          18  20256.2  27211.6             63.2  2.6e-12
```

Each step lowers the deviance (from 20,634 to 20,256), and we can measure the contributions: the zone removes 79 (for 5 parameters), age 208 (6 parameters), the bonus-malus 28 (1 parameter), the rest 63. All these drops are much larger than what chance would give (a $\chi^2$ with 5 degrees of freedom rarely exceeds 11). **The deviance is a sum over 63,000 contracts and can only be read by comparison**: its absolute value says nothing.

> ⚠️ **The residuals of a count model are unreadable contract by contract.** With a mean of 0.06 claims per contract, deviance residuals fall into two or three separate clumps, one per number of claims. So we check the goodness of fit by **grouping** the contracts (by tenth of the tariff, by age class, by zone) and comparing observed and predicted claims in each group, as with the calibration curve of Volume III (section 5.2).

### 2.4.2 Continuous variables: classes, splines, interactions

The driver's age is continuous, but its effect is not a straight line: the risk is high before 25, then almost flat. There are three ways to code it: a **linear variable** (a single coefficient: $\ln\mu$ varies with a constant slope), **classes** (one relativity per band, as in our tariff) or a **spline** (a smooth curve with a few degrees of freedom). We decide between them on the following year, with the **out-of-time** deviance (2024):

```python hide
def fit_pois(fo, data=tr):
    return smf.glm(fo, data, family=sm.families.Poisson(), offset=np.log(data["exposure"])).fit()
rest = "power + C(zone, Treatment('Zone C')) + bonus_malus + C(use) + C(fuel) + vehicle_age"
y24n = te["n_claims"].values; e24n = te["exposure"].values
def dev24(m_):
    return poisson_deviance(y24n, m_.predict(te, offset=np.zeros(len(te))) * e24n)
variants = {"linear age": fit_pois("n_claims ~ driver_age + " + rest),
            "age in 7 classes": freq,
            "age as a spline (5 d.f.)": fit_pois("n_claims ~ bs(driver_age, df=5) + " + rest),
            "classes + age × use interaction": fit_pois(formula + " + C(age_class, Treatment('40-49')):C(use)")}
tab_v = pd.DataFrame({"parameters": [len(m_.params) for m_ in variants.values()],
                      "AIC (2022-2023)": [m_.aic for m_ in variants.values()],
                      "2024 deviance": [dev24(m_) for m_ in variants.values()]}, index=list(variants))
flat_mod = fit_pois("n_claims ~ 1"); dev_flat24 = dev24(flat_mod)
NUM("dv_lin", tab_v.loc["linear age", "2024 deviance"]); NUM("dv_cl", tab_v.loc["age in 7 classes", "2024 deviance"])
NUM("dv_sp", tab_v.loc["age as a spline (5 d.f.)", "2024 deviance"]); NUM("dv_int", tab_v.loc["classes + age × use interaction", "2024 deviance"])
NUM("dv_flat", dev_flat24)
m_int = variants["classes + age × use interaction"]
lr_int = freq.deviance - m_int.deviance; df_int = int(round(m_int.df_model - freq.df_model))
NUM("lr_int", lr_int); NUM("df_int", df_int); NUM("p_int", stats.chi2.sf(lr_int, df_int))
```
<!--output-->
```text
NUM dv_lin 12110.932911320639
NUM dv_cl 12054.345521736042
NUM dv_sp 12067.681028137798
NUM dv_int 12053.936767407971
NUM dv_flat 12226.325521577664
NUM lr_int 5.120272865311563
NUM df_int 6
NUM p_int 0.5284824899259251
```

```python hide-code
print(tab_v.round(1).to_string())
```
<!--output-->
```text
                                 parameters  AIC (2022-2023)  2024 deviance
linear age                               13          27312.4        12110.9
age in 7 classes                         18          27211.6        12054.3
age as a spline (5 d.f.)                 17          27232.0        12067.7
classes + age × use interaction          24          27218.5        12053.9
```

The **linear** variable is clearly worse (a 2024 deviance of 12,111 against 12,054 for the seven classes): the model imposes a continuous slope where the effect is a **jump** for young drivers. The **spline** does better than the linear term but not as well as the classes (12,068): here the programmed truth is a step function (under 25, over 70), which classes match better than a smooth curve. On real data, with a more gradual effect, the conclusion could be reversed; we test. Finally, the age × use **interaction** adds nothing (a drop in deviance of 5.1 for 6 parameters, $p=0.53$): **the test says not to keep it**, and the programmed truth contains none. A model without the interaction is a tariff that is more readable, more stable and easier to justify.

### 2.4.3 Regularization: when there are too many cells

Now imagine a finer tariff: one relativity per **combination** of zone × power × age class, that is more than 300 cells. Several are almost empty, and there the maximum likelihood estimator says anything at all (a cell with 8 years of exposure and one claim "has" a frequency of 12.5%). **Regularization** (Volume II, section 1.5) penalizes large coefficients. For a Poisson model, with a ridge penalty of strength $\alpha$, we minimize $D(\beta)/(2n)+\tfrac{\alpha}{2}\lVert\beta\rVert_2^2$.

```python hide
from sklearn.linear_model import PoissonRegressor
cell = pd.get_dummies(pol["zone"] + "|" + pol["power"].astype(str) + "|" + pol["age_class"], dtype=float)
main = pd.get_dummies(pol[["zone", "age_class", "use", "fuel"]], dtype=float)
num = ((pol[["power", "bonus_malus", "vehicle_age"]] - pol[["power", "bonus_malus", "vehicle_age"]].mean()) / pol[["power", "bonus_malus", "vehicle_age"]].std())
Xc = pd.concat([main, num, cell], axis=1)
X_cell_tr = Xc.loc[tr.index].values; X_cell_te = Xc.loc[te.index].values
y_tr = (tr["n_claims"] / tr["exposure"]).values; e_tr = tr["exposure"].values
NUM("n_cells", cell.shape[1])
rows = []
for al in (1e-6, 1e-5, 1e-4, 1e-3, 1e-2):
    rg = PoissonRegressor(alpha=al, max_iter=500).fit(X_cell_tr, y_tr, sample_weight=e_tr)
    rows.append((al, poisson_deviance(y24n, rg.predict(X_cell_te) * e24n)))
tab_reg = pd.DataFrame(rows, columns=["alpha", "2024 deviance"]).set_index("alpha")
best = tab_reg["2024 deviance"].idxmin()
NUM("reg_best", best); NUM("reg_dev_best", tab_reg["2024 deviance"].min()); NUM("reg_dev_weak", tab_reg["2024 deviance"].iloc[0]); NUM("reg_dev_strong", tab_reg["2024 deviance"].iloc[-1])
```
<!--output-->
```text
NUM n_cells 378
NUM reg_best 0.001
NUM reg_dev_best 12057.656807874602
NUM reg_dev_weak 12265.07359253479
NUM reg_dev_strong 12076.779541058128
```

```python
from sklearn.linear_model import PoissonRegressor
reg = PoissonRegressor(alpha=1e-4, max_iter=500)              # alpha = strength of the (ridge) penalty
reg.fit(X_cell_tr, y_tr, sample_weight=e_tr)                  # frequency per unit of exposure, weighted by exposure
```

```python hide-code
print(tab_reg.round(1).to_string())
```
<!--output-->
```text
          2024 deviance
alpha                  
0.000001        12265.1
0.000010        12234.6
0.000100        12130.9
0.001000        12057.7
0.010000        12076.8
```

On the 378 cells, the 2024 deviance is bad when the penalty is too weak (12,265 for $\alpha=10^{-6}$: the model learns the noise of the empty cells), improves up to an optimum (12,058 for $\alpha=1.0\times10^{-3}$), then gets worse when the penalty crushes the relativities (12,077 for $\alpha=10^{-2}$, while the flat tariff is at 12,226). Like any hyperparameter, $\alpha$ is tuned **out of time** or by cross-validation with blocks of years (Volume III, section 1.5). Even at its optimum, the model with cells does no better than the GLM without cells (12,054): the fineness of a tariff pays only if it is tamed, and it does not always pay.

### 2.4.4 Credibility theory

Credibility answers a question we ask every time a segment is small: **how far should we believe a group's own experience, compared with the portfolio average?** If zone F had only 40 years of exposure and 6 claims (15%), the portfolio average of 6.6% would be more reliable than the observed 15%. Conversely, a segment with 10,000 years of exposure should be believed.

The credibility estimator is a weighted average:
$$\hat\lambda_g=Z_g\,\bar x_g+(1-Z_g)\,\mu,\qquad Z_g=\frac{w_g}{w_g+k},$$
where $\bar x_g$ is the observed frequency of group $g$, $\mu$ the overall mean, $w_g$ the exposure of the group and $k$ a constant, **the 50% credibility point**: a group with exposure $k$ has $Z=1/2$. The coefficient $Z_g$ grows from 0 to 1 with the volume.

**Worked by hand.** With $\mu=6.6$% and $k=500$ years of exposure: a group of 1,000 years at 5.0% gets $Z=1{,}000/1{,}500=0.667$, hence $0.667\times5.0+0.333\times6.6=5.5$%; a group of 50 years at 12% gets $Z=50/550=0.091$, hence $0.091\times12+0.909\times6.6=7.1$%. The first is largely believed (we remove a third of its gap to the mean), the second is pulled almost entirely back to the mean.

> 📐 **Why this form, and where does $k$ come from?** The **Bühlmann–Straub** model assumes that each group has a "true" rate $\Lambda_g$ drawn from a distribution with mean $\mu$ and variance $a$ (the **heterogeneity between groups**), and that, given $\Lambda_g$, the frequency observed over an exposure $w$ has variance $s^2/w$ on average (the **process variance**). Among all the linear estimators of $\Lambda_g$, the best in the least squares sense is the weighted average above, with $k=s^2/a$. We estimate $s^2$ by the within-group variance (between years, for the same group) and $a$ by the between-group variance corrected for the process noise. **The credibility point is the noise-to-signal ratio.**
>
> In the case of frequency, with the Poisson–Gamma distribution of section 2.1.3 (rate $\lambda\Theta$, $\Theta$ with mean 1 and variance $\alpha$), credibility is **exact**: the posterior mean of $\lambda\Theta$ given $N$ claims over an exposure $e$ is $\lambda\,(r+N)/(r+\lambda e)$ with $r=1/\alpha$, that is $Z\,(N/e)+(1-Z)\lambda$ with $Z=e/(e+k)$ and $k=1/(\alpha\lambda)$. For an individual contract, $k=1/(0.4\times0.066)\approx38$ years of exposure.

Let us apply it to a real problem: **pricing cells** zone × power × use ($6\times9\times2=108$ cells, of very unequal size). We estimate the frequency of each cell on 2022 and 2023, apply Bühlmann–Straub credibility (years as periods of the same group), then judge these estimates on **2024**, against the raw experience and against the overall mean.

```python hide
pol["cell"] = pol["zone"] + "|" + pol["power"].astype(str) + "|" + pol["use"]
g = pol[pol["year"] <= 2023].groupby(["cell", "year"]).agg(n=("n_claims", "sum"), e=("exposure", "sum")).reset_index()
fr = g.pivot(index="cell", columns="year", values="n") / g.pivot(index="cell", columns="year", values="e")
wt = g.pivot(index="cell", columns="year", values="e")
cs = buhlmann_straub(fr.values, wt.fillna(0).values)
Z = cs["Z"]; cred = Z * cs["xi"] + (1 - Z) * cs["mu"]
t24 = pol[pol["year"] == 2024].groupby("cell").agg(n=("n_claims", "sum"), e=("exposure", "sum"))
dd = pd.DataFrame({"raw": cs["xi"], "credibility": cred, "mean": cs["mu"]}, index=fr.index).join(t24, how="inner")
dev_c = {k: poisson_deviance(dd["n"], (dd[k] * dd["e"]).clip(lower=1e-6)) for k in ("raw", "credibility", "mean")}
NUM("bs_mu", cs["mu"]); NUM("bs_k", cs["k"]); NUM("n_cell", len(fr)); NUM("z_med", np.median(Z)); NUM("z_min", Z.min()); NUM("z_max", Z.max())
NUM("w_med", np.median(cs["wi"]))
NUM("dc_raw", dev_c["raw"]); NUM("dc_cred", dev_c["credibility"]); NUM("dc_mean", dev_c["mean"])
fig, ax = plt.subplots(figsize=(6.6, 4.0))
ax.scatter(cs["wi"], 100 * cs["xi"], s=14, color=MUTED, alpha=0.8, label="raw frequency 2022-2023")
ax.scatter(cs["wi"], 100 * cred, s=14, color=BLUE, alpha=0.9, label="after credibility")
ax.axhline(100 * cs["mu"], color=ORANGE, lw=1.2, ls="--"); ax.set_xscale("log")
ax.set_xlabel("exposure of the cell 2022-2023 (years, logarithmic scale)"); ax.set_ylabel("annual frequency (%)")
ax.set_title("Credibility pulls the small cells toward the mean"); ax.legend(frameon=False, fontsize=8, loc="upper right")
fig.tight_layout(); fig.savefig("figures/ch02-credibility.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM bs_mu 0.06577331851226549
NUM bs_k 502.60879497229814
NUM n_cell 108
NUM z_med 0.3251409378486151
NUM z_min 0.01959220762766492
NUM z_max 0.836729916704098
NUM w_med 242.16649999999998
NUM dc_raw 276.89357715334336
NUM dc_cred 140.67664848729157
NUM dc_mean 195.04650798216386
```

![Annual frequency of each pricing cell, raw (gray) and after credibility (blue), by exposure; the orange line is the portfolio mean. The small cells, very scattered, are pulled back toward the mean.](figures/ch02-credibility.png)

The estimation gives a mean of 6.6%, a credibility point of $k\approx503$ years of exposure (much more than the 38 of an individual contract, because the cells gather hundreds of contracts whose *residual* heterogeneity is small) and a median credibility of 33% for a median cell of 242 years of exposure. On 2024, the deviance of the cell frequencies is 277 for the raw experience, 195 for the overall mean and **141 for the credibility estimator**: it beats both, because it follows the data where they are plentiful and is conservative elsewhere.

> 🧪 **Credibility and GLMs.** Both meet the same need with different tools. The **GLM** shares information between cells *through the structure* (one zone relativity and one power relativity hold for all the cells: an additive model on the logarithmic scale); **credibility** shares it *through the mean* (a cell is pulled toward the group). In practice, we combine them: the GLM gives the prior mean of each cell, and credibility doses the gap between the cell's experience and this prior. The theory of random-effects models (Volume II, section 1.7) is its modern form.

### 2.4.5 GLM or boosting?

Volume III showed how often **gradient boosting** wins on tabular data. For pricing, the question is: what is the point of a GLM, which is more rigid? Let us compare them on the frequency, with a Poisson objective, 200 shallow trees (eight leaves), validated out of time:

```python hide
import lightgbm as lgb
cols = ["driver_age", "power", "zone", "bonus_malus", "use", "fuel", "vehicle_age"]
Xg = pol[cols].copy()
for c in ("zone", "use", "fuel"):
    Xg[c] = Xg[c].astype("category")
def lgbm(mono=None, n=200):
    p = dict(objective="poisson", n_estimators=n, learning_rate=0.03, num_leaves=8, min_child_samples=300, subsample=0.8,
             subsample_freq=1, colsample_bytree=0.8, random_state=0, n_jobs=1, verbose=-1, deterministic=True, force_row_wise=True)
    if mono: p["monotone_constraints"] = mono
    return lgb.LGBMRegressor(**p).fit(Xg.loc[tr.index], y_tr, sample_weight=e_tr)
mono = [0, 1, 0, 1, 0, 0, 0]
g1 = lgbm(); g2 = lgbm(mono); g3 = lgbm(None, 600)
dev_g = {"boosting, 200 trees": poisson_deviance(y24n, g1.predict(Xg.loc[te.index]) * e24n),
         "boosting, monotonicity constraints": poisson_deviance(y24n, g2.predict(Xg.loc[te.index]) * e24n),
         "boosting, 600 trees": poisson_deviance(y24n, g3.predict(Xg.loc[te.index]) * e24n)}
tab_g = pd.DataFrame({"2024 deviance": {"flat tariff": dev_flat24, "GLM (age in classes)": dev24(freq), **dev_g}})
NUM("dg_glm", dev24(freq)); NUM("dg_b200", dev_g["boosting, 200 trees"]); NUM("dg_bmono", dev_g["boosting, monotonicity constraints"]); NUM("dg_b600", dev_g["boosting, 600 trees"])
```
<!--output-->
```text
NUM dg_glm 12054.345521736042
NUM dg_b200 12072.321865946842
NUM dg_bmono 12072.747073174884
NUM dg_b600 12109.904041957643
```

```python hide-code
print(tab_g.round(1).to_string())
```
<!--output-->
```text
                                    2024 deviance
flat tariff                               12226.3
GLM (age in classes)                      12054.3
boosting, 200 trees                       12072.3
boosting, monotonicity constraints        12072.7
boosting, 600 trees                       12109.9
```

The GLM gets 12,054; boosting 12,072 with 200 trees, 12,073 with monotonicity constraints on power and the bonus-malus, and 12,110 with 600 trees (it drifts: more trees mean more overfitting). **Boosting does no better than the GLM here**, and this is no accident: the programmed truth is **multiplicative and without interactions**, exactly the form of a GLM. Boosting has nothing to discover that the GLM does not already know, and it pays for its flexibility in variance.

On real data, where interactions and nonlinearities exist, boosting sometimes wins; insurers then use it in three ways. (1) **As a reference**: if boosting clearly beats the GLM, there is a structure that the GLM misses, and it is worth looking for. (2) **As a source of variables**: we spot the important interactions (with SHAP, Volume III, section 5.3) and add them to the GLM. (3) **In production**, with monotonicity constraints and explainability, when the regulator and the market accept it. What counts is not the algorithm: it is the **readability** of the tariff, the **stability** of its relativities from one year to the next, and the ability to **justify** every difference in price.

> ✅ **Key takeaways.**
> - We compare GLMs by their **deviance** and with a likelihood ratio test; the absolute value of the deviance means nothing.
> - The shape of a continuous variable (linear, classes, spline) is chosen **out of time**; an interaction is kept only if it clearly improves the deviance.
> - **Regularization** tames cells that are too fine; its strength is tuned out of time.
> - **Credibility** $Z=w/(w+k)$ weighs own experience against the mean; $k$ is the ratio of the process variance to the heterogeneity between groups. It beats both the raw experience and the overall mean on unequal cells.
> - Boosting does not beat a GLM when the true structure is multiplicative and without interactions; it is above all a yardstick, not a replacement.

> 📒 **Practice.** Workbook, chapter 2: application 2.7 and exercises 2.9 to 2.10 (deviance and test, Bühlmann–Straub credibility, GLM versus boosting).
