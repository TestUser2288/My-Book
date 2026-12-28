## 2.1 Frequency and severity models

Over a year, an auto insurance contract produces either nothing (most often), or one claim, or, rarely, several. When there is a claim, its amount ranges from a few dozen dollars to several million. This section **separates these two sources of randomness**, because they obey neither the same distributions nor the same risk factors, and then **puts them back together** to describe what the portfolio will cost over a year.

### 2.1.1 The cost of a contract: a number, then an amount

Let $N$ be the number of claims of a contract over the period and $X_1,\dots,X_N$ their amounts. The **total cost** is
$$S=\sum_{k=1}^{N}X_k,\qquad S=0\ \text{if } N=0.$$
This is the structure of the **collective risk model**: $N$ is the *frequency* (a count variable), and the $X_k$ form the *severity* (positive amounts). We usually assume that the $X_k$ are **independent of each other and independent of $N$**, and identically distributed. These assumptions are wrong in a thousand ways (one storm causes many claims at once), but they give a starting point we can compute with, and at the end of the section we will see what they cost.

**Worked by hand.** Five contracts, one year each:

| Contract | Claims $N$ | Amounts (\$) | Cost $S$ (\$) |
|---|---|---|---|
| 1 | 0 | — | 0 |
| 2 | 1 | 1,800 | 1,800 |
| 3 | 0 | — | 0 |
| 4 | 2 | 900; 2,400 | 3,300 |
| 5 | 0 | — | 0 |

The mean frequency is $3/5=0.6$ claims per contract per year. The mean severity is $(1{,}800+900+2{,}400)/3=1{,}700$ dollars. The mean cost per contract is $5{,}100/5=1{,}020$ dollars, and we do find $0.6\times1{,}700=1{,}020$: **the mean cost is the product of the mean frequency and the mean severity**. This equality, proved below, is the foundation of all pricing.

Let us look at our data. Each row of `pol` is a contract over one year, with its **exposure** (the fraction of the year during which the contract was in force: 0.5 for a contract canceled at the end of June).

```python
summary = pol.groupby("year").agg(contracts=("policy_id", "size"), exposure=("exposure", "sum"),
                                  claims=("n_claims", "sum"))
summary["frequency"] = summary["claims"] / summary["exposure"]     # claims per year of exposure
print(summary.round(3))
```
<!--output-->
```text
      contracts   exposure  claims  frequency
year                                         
2022      30244  26199.870    1679      0.064
2023      32741  28320.718    1907      0.067
2024      37015  32080.943    2136      0.067
```

The exposure grows from one year to the next (the portfolio is expanding), and the frequency stays close to 6.6%: this is what we expect from a stable portfolio.

### 2.1.2 Counting claims: Poisson and exposure

The reference model for a number of claims is the **Poisson distribution**:
$$P(N=k)=e^{-\mu}\frac{\mu^k}{k!},\qquad E[N]=\mathrm{Var}(N)=\mu.$$
It has a justification: if claims occur independently of each other, at a constant rate, the number of claims over a given duration follows a Poisson distribution. For a contract with exposure $e_i$ and **annual rate** $\lambda$, we therefore set $N_i\sim\mathrm{Poisson}(e_i\lambda)$: a contract covered for six months expects half as many claims as a one-year contract. The exposure enters the model as an **offset**: $\ln\mu_i=\ln e_i+\ln\lambda$, that is, an explanatory variable whose coefficient is forced to equal 1.

> 📐 **Estimator of the rate.** The log-likelihood of $n$ contracts is $\ell(\lambda)=\sum_i\bigl[N_i\ln(e_i\lambda)-e_i\lambda-\ln N_i!\bigr]$. Differentiating, $\ell'(\lambda)=\sum_i N_i/\lambda-\sum_i e_i=0$, hence
> $$\hat\lambda=\frac{\sum_i N_i}{\sum_i e_i}.$$
> The estimated rate is the **total number of claims divided by the total exposure**, not by the number of contracts. The Fisher information is $\sum_i e_i/\lambda$, so $\mathrm{Var}(\hat\lambda)\approx\lambda/\sum_i e_i$: for a given rate, the uncertainty depends only on the total exposure.

On our data, $\hat\lambda=6.61$% per year of exposure, with a standard error of 0.09 points (for a total exposure of 86,602 years). If we had divided by the number of contracts instead of the exposure, we would have obtained 5.72%, a rate **underestimated** by 13% because incomplete contracts count as a full year: a classic, silent mistake, and one that distorts the price.

> ⚠️ **Exposure or number of contracts?** The denominator of a frequency is the duration of coverage, not the number of rows. A tariff built with "per contract" frequencies systematically underestimates the risk when the portfolio contains many incomplete contracts (new business during the year, cancellations).

### 2.1.3 When the variance exceeds the mean: the negative binomial

The Poisson distribution forces $\mathrm{Var}(N)=E[N]$. But in a real portfolio, two contracts with the same observable characteristics do not carry the same risk: one driver is careful, the other is not. This **unobserved** risk adds variability. Let us model it with a random factor $\Theta$ of mean 1: given $\Theta$, the number of claims is Poisson with mean $\mu\Theta$. If $\Theta$ follows a Gamma distribution with mean 1 and variance $\alpha$, the distribution of $N$ becomes a **negative binomial**, and we have
$$E[N]=\mu,\qquad \mathrm{Var}(N)=E[\mathrm{Var}(N\mid\Theta)]+\mathrm{Var}(E[N\mid\Theta])=\mu+\alpha\mu^2.$$

> 📐 **Poisson–Gamma = negative binomial.** Set $r=1/\alpha$; $\Theta\sim\mathrm{Gamma}(r,\text{rate } r)$. Then
> $$P(N=k)=\int_0^\infty e^{-\mu\theta}\frac{(\mu\theta)^k}{k!}\,\frac{r^r\theta^{r-1}e^{-r\theta}}{\Gamma(r)}\,d\theta=\frac{\Gamma(k+r)}{k!\,\Gamma(r)}\Bigl(\frac{r}{r+\mu}\Bigr)^{r}\Bigl(\frac{\mu}{r+\mu}\Bigr)^{k},$$
> the negative binomial distribution with parameters $r$ and $p=r/(r+\mu)$. When $\alpha\to0$ (no heterogeneity), we get the Poisson distribution back.

A numerical check is reassuring: when we simulate one million contracts with $\mu=1$ and $\alpha=0.5$, the empirical variance is 1.50, against a theoretical value of $\mu+\alpha\mu^2=1.5$.

How large is the phenomenon in our portfolio? Since the claim rate is low, the overdispersion is discreet: the variance-to-mean ratio of a contract is $1+\alpha\mu\approx1+0.4\times0.066$, or about $1.03$. A Poisson model with the explanatory variables gives a **Pearson dispersion** of 1.027; a negative binomial model estimates $\hat\alpha=0.47$ with a standard error of 0.09. The estimate is imprecise (the variance is a second-order moment), but it clearly rules out zero. The **programmed truth** is $\alpha=0.4$: the estimate is less than two standard errors away.

Why worry if the effect is so discreet? Because it is paid for in the **tails**: contracts with several claims are far more frequent than Poisson predicts.

```python hide-code
Fcount = ("n_claims ~ C(age_class, Treatment('40-49')) + power + C(zone, Treatment('Zone C'))"
          " + bonus_malus + C(use) + C(fuel) + vehicle_age")
mod_p = smf.glm(Fcount, pol, family=sm.families.Poisson(), offset=np.log(pol["exposure"])).fit()
mod_nb = smf.negativebinomial(Fcount, pol, offset=np.log(pol["exposure"])).fit(disp=0)
mu = mod_p.fittedvalues.values
alpha = float(mod_nb.params["alpha"]); r = 1 / alpha
obs = pol["n_claims"].clip(upper=3).value_counts().sort_index()
th_p = [stats.poisson.pmf(k, mu).sum() for k in range(3)]; th_p.append(len(mu) - sum(th_p))
th_n = [stats.nbinom.pmf(k, r, r / (r + mu)).sum() for k in range(3)]; th_n.append(len(mu) - sum(th_n))
tab = pd.DataFrame({"observed": obs.values, "Poisson": np.round(th_p, 1), "negative binomial": np.round(th_n, 1)},
                   index=["0", "1", "2", "3 or more"])
print(tab)
```
<!--output-->
```text
           observed  Poisson  negative binomial
0             94559  94471.3            94556.0
1              5168   5340.7             5180.0
2               265    183.1              250.9
3 or more         8      5.0               13.1
```

```python hide
phi = float(mod_p.pearson_chi2 / mod_p.df_resid)
NUM("phi_pearson", phi); NUM("alpha_nb", alpha); NUM("alpha_se", float(mod_nb.bse["alpha"]))
NUM("two_obs", int(obs.get(2, 0))); NUM("two_poisson", th_p[2]); NUM("two_nb", th_n[2])
NUM("three_obs", int(obs.get(3, 0))); NUM("three_poisson", th_p[3]); NUM("three_nb", th_n[3])
rng = np.random.default_rng(0)
theta = rng.gamma(2.0, 0.5, 1_000_000)          # mean 1, variance 0.5
NUM("var_sim", float(rng.poisson(theta).var()))
lam_hat = pol["n_claims"].sum() / pol["exposure"].sum()
NUM("freq", lam_hat); NUM("se_freq", np.sqrt(lam_hat / pol["exposure"].sum()))
NUM("expo", pol["exposure"].sum()); NUM("freq_contract", pol["n_claims"].sum() / len(pol))
NUM("exp_bias", 1 - (pol["n_claims"].sum() / len(pol)) / lam_hat)
NUM("claims_total", int(pol["n_claims"].sum()))
```
<!--output-->
```text
NUM phi_pearson 1.0266522409733678
NUM alpha_nb 0.474023236608274
NUM alpha_se 0.08984073028959412
NUM two_obs 265
NUM two_poisson 183.05005415719904
NUM two_nb 250.92562742686846
NUM three_obs 8
NUM three_poisson 5.0420869472727645
NUM three_nb 13.139254667432397
NUM var_sim 1.5030294464639997
NUM freq 0.06607273490349727
NUM se_freq 0.0008734707310926153
NUM expo 86601.53099999999
NUM freq_contract 0.05722
NUM exp_bias 0.13398469000000013
NUM claims_total 5722
```

The table compares, among 100,000 contracts, the number of contracts with 0, 1, 2 or 3 or more claims with what each model predicts (using the means fitted contract by contract): Poisson predicts 183.1 contracts with two claims, the negative binomial 250.9, and we observe 265. For three claims or more: 5.0, 13.1 and 8 observed. The gaps are modest in absolute value but systematic: **Poisson underestimates the contracts with multiple claims**, and the negative binomial catches up with them.

> 🧪 **Excess zeros?** People sometimes think of "zero-inflated" models when there are many contracts without a claim. Here the table shows that the zeros are correctly predicted by both distributions (the mass at zero comes from the low claim rate, not from a population of "immune" contracts). A zero-inflated model would have added nothing. Keep it for the cases where the diagnosis justifies it (Volume II, section 2.6).

### 2.1.4 Severity: very asymmetric amounts

Let us move on to the amounts. The claims here are of two kinds: **property damage** (a car body) and **bodily injury** (an injured person). The table, in 2024 dollars, gives the count, the mean, the median and the maximum of each type.

```python hide-code
tab = clm.groupby("type")["adj"].agg(count="count", mean="mean", median="median", maximum="max").round(0).astype(int)
print(tab)
```
<!--output-->
```text
          count   mean  median  maximum
type                                   
bodily      576  55383   10315  2576725
property   5146   2733    2338    16694
```

Two sentences sum up the table. **For property damage**, the mean and the median are close (\$2,733 and \$2,338): the distribution is moderately asymmetric. **For bodily injury**, the mean (\$55,383) is **more than five times the median** (\$10,315): a few enormous claims pull the mean upward, up to \$2,576,725 for the largest one. In such a case, **the mean is unstable**: removing the costliest claim of a year moves it by several percent.

```python hide
prop = clm[clm["type"] == "property"]; bod = clm[clm["type"] == "bodily"]
NUM("mean_prop", prop["adj"].mean()); NUM("med_prop", prop["adj"].median())
NUM("mean_bod", bod["adj"].mean()); NUM("med_bod", bod["adj"].median()); NUM("max_bod", bod["adj"].max())
NUM("share_bod", len(bod) / len(clm))
# Gamma whose mean depends on the variables: the shape is the inverse of the dispersion
mg = smf.glm("amount ~ power + C(zone, Treatment('Zone C')) + I(year - 2022)", clm[clm["type"] == "property"],
             family=sm.families.Gamma(sm.families.links.Log())).fit(scale="X2")
NUM("shape_prop", 1 / mg.scale); NUM("coef_power", mg.params["power"]); NUM("infl_est", np.exp(mg.params["I(year - 2022)"]) - 1)
NUM("cv_prop", float(np.sqrt(mg.scale)))
```
<!--output-->
```text
NUM mean_prop 2732.7612772638945
NUM med_prop 2338.48
NUM mean_bod 55383.07720555556
NUM med_bod 10314.5696
NUM max_bod 2576724.8000000003
NUM share_bod 0.10066410346032856
NUM shape_prop 2.3379018128411446
NUM coef_power 0.049992733864592166
NUM infl_est 0.04425063115118011
NUM cv_prop 0.6540137305799532
```

The **Gamma** distribution suits property damage claims well: it is positive and asymmetric, and with mean $\mu$ and shape $k$ its variance is $\mu^2/k$, hence a constant **coefficient of variation** $1/\sqrt k$. A Gamma whose mean depends on the variables is precisely the generalized linear model for severity (section 2.2). On the property damage claims, the estimated shape is $\hat k=2.34$ (coefficient of variation 0.65); the programmed shape is 2.5. The coefficient of power is 0.050 (programmed value: 0.05) and the estimated inflation reaches 4.4% per year (programmed value: 4%).

For bodily injury claims, no usual distribution holds from one end to the other: the body of the distribution looks like a lognormal, but the large amounts stretch much further than a lognormal allows. Two tools describe this behavior.

**The chart of the amounts on a logarithmic scale** shows the two populations: property damage claims concentrate between \$1,000 and \$10,000, bodily injury claims spread from a few dozen dollars to several million.

**The mean excess function** $e(u)=E[X-u\mid X>u]$ measures, for a threshold $u$, what we lose *on average beyond the threshold*. For a **light-tailed** distribution (exponential, Gamma), $e(u)$ becomes constant or decreases; for a **heavy-tailed** distribution of the Pareto type, $e(u)$ **increases with $u$**. The empirical version, computed on all claims, clearly increases: at $u=10{,}000$ dollars, a claim that exceeds this threshold exceeds it by \$88,264 on average; at $u=100{,}000$ dollars, by \$170,057.

```python hide
def mean_excess(x, u):
    return float(x[x > u].mean() - u) if (x > u).sum() >= 15 else np.nan
for u, key in ((10_000, "e10"), (100_000, "e100")):
    NUM(key, mean_excess(clm["adj"].values, u))
style.setup()
fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.0))
b = np.linspace(1.5, 6.6, 46)
ax[0].hist(np.log10(prop["adj"]), bins=b, density=True, color=BLUE, alpha=0.75, label="property damage")
ax[0].hist(np.log10(bod["adj"]), bins=b, density=True, color=ORANGE, alpha=0.65, label="bodily injury")
ax[0].set_xticks([2, 3, 4, 5, 6]); ax[0].set_xticklabels(["100", "1,000", "10,000", "100,000", "1 million"])
ax[0].set_xlabel("claim amount (2024 dollars, logarithmic scale)"); ax[0].set_ylabel("density")
ax[0].set_title("Two populations of claims"); ax[0].legend(frameon=False)
us = np.unique(np.quantile(clm["adj"], np.linspace(0.05, 0.985, 60)))
ee = [mean_excess(clm["adj"].values, u) for u in us]
ax[1].plot(us / 1000, np.array(ee) / 1000, color=VIOLET, lw=1.6)
ax[1].set_xlabel("threshold $u$ (thousands of dollars)"); ax[1].set_ylabel("mean excess $e(u)$ (thousands of dollars)")
ax[1].set_title("The mean excess grows with the threshold: heavy tail")
fig.tight_layout(); fig.savefig("figures/ch02-severity.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM e10 88263.5169164557
NUM e100 170057.2267956044
```

![Left: density of the amounts (logarithmic scale) of property damage and bodily injury claims, in 2024 dollars. Right: empirical mean excess function; its growth indicates a heavy tail.](figures/ch02-severity.png)

### 2.1.5 The tail: threshold, generalized Pareto distribution and large claims

When large claims dominate, we model them separately. The **Pickands–Balkema–de Haan** theorem (Volume II, section 6.5) says that, for almost any distribution, the excesses over a high enough threshold $u$ approximately follow a **generalized Pareto distribution** (GPD):
$$P(X-u>y\mid X>u)=\Bigl(1+\xi\,\frac{y}{\sigma}\Bigr)^{-1/\xi},\qquad y>0,$$
with a **tail index** $\xi>0$ for a heavy tail. The index $\xi$ controls everything: moments of order $m$ exist only if $\xi<1/m$. With $\xi>0.5$, **the variance is infinite**; with $\xi>1$, so is the mean. The programmed severity contains a Pareto tail with exponent $\alpha=1.8$, that is $\xi=1/\alpha\approx0.56$: in theory, then, the variance of these claims is infinite. We know it here only because we programmed it ourselves.

It remains to choose **the threshold**, a classic compromise: too low, and the GPD model fits badly (bias); too high, and too few excesses are left (variance). So we fit the GPD for several thresholds and see whether $\hat\xi$ **stabilizes**.

```python hide
x_all = clm["adj"].values
def gpd_xi(x, u):
    ex = x[x > u] - u
    c, _, sc = stats.genpareto.fit(ex, floc=0)
    return c, sc, len(ex)
thresholds = [30_000, 50_000, 75_000, 100_000, 150_000, 200_000]
rng = np.random.default_rng(1)
rows = []
for u in thresholds:
    c, sc, k = gpd_xi(x_all, u)
    xis = []
    for _ in range(200):
        xb = rng.choice(x_all, len(x_all))
        xis.append(gpd_xi(xb, u)[0])
    rows.append((u, k, c, sc, np.percentile(xis, 2.5), np.percentile(xis, 97.5)))
tab_gpd = pd.DataFrame(rows, columns=["threshold", "excesses", "xi", "scale", "xi_low", "xi_high"])
i100 = tab_gpd.index[tab_gpd["threshold"] == 100_000][0]
NUM("xi100", tab_gpd.loc[i100, "xi"]); NUM("xi100_low", tab_gpd.loc[i100, "xi_low"]); NUM("xi100_high", tab_gpd.loc[i100, "xi_high"])
NUM("k100", int(tab_gpd.loc[i100, "excesses"])); NUM("sc100", tab_gpd.loc[i100, "scale"])
NUM("xi30", tab_gpd.loc[0, "xi"]); NUM("k30", int(tab_gpd.loc[0, "excesses"]))
NUM("xi200", tab_gpd.loc[5, "xi"]); NUM("k200", int(tab_gpd.loc[5, "excesses"]))
NUM("xi_min", tab_gpd["xi"].min()); NUM("xi_max", tab_gpd["xi"].max())
large = clm[clm["adj"] > 100_000]
NUM("share_large_n", len(large) / len(clm)); NUM("share_large_cost", large["adj"].sum() / clm["adj"].sum()); NUM("n_large", len(large))
top = clm["adj"].sort_values(ascending=False)
NUM("top10_share", top.head(10).sum() / top.sum()); NUM("top50_share", top.head(50).sum() / top.sum())
fig, ax = plt.subplots(figsize=(6.2, 3.8))
ax.errorbar(np.arange(len(thresholds)), tab_gpd["xi"], yerr=[tab_gpd["xi"] - tab_gpd["xi_low"], tab_gpd["xi_high"] - tab_gpd["xi"]],
            fmt="o", color=BLUE, capsize=3, lw=1.4)
ax.axhline(1 / 1.8, color=ORANGE, ls="--", lw=1.2); ax.text(5.15, 1 / 1.8, "programmed tail\n$\\xi = 0.56$", color=ORANGE, va="center", fontsize=9)
ax.set_xticks(np.arange(len(thresholds))); ax.set_xticklabels([f"\\${u:,}\n({int(k)})" for u, k in zip(tab_gpd["threshold"], tab_gpd["excesses"])], fontsize=8)
ax.set_xlim(-0.4, 6.5); ax.set_xlabel("threshold (number of excesses)"); ax.set_ylabel("estimated tail index $\\hat\\xi$")
ax.set_title("The tail index by threshold (95% bootstrap interval)")
fig.tight_layout(); fig.savefig("figures/ch02-gpd.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM xi100 0.6640936536357235
NUM xi100_low 0.354013798609708
NUM xi100_high 0.9341718905762805
NUM k100 91
NUM sc100 72867.30417584465
NUM xi30 0.4683057843808869
NUM k30 167
NUM xi200 0.2708153908279517
NUM k200 34
NUM xi_min 0.2708153908279517
NUM xi_max 0.6640936536357235
NUM share_large_n 0.015903530234183852
NUM share_large_cost 0.534668566307307
NUM n_large 91
NUM top10_share 0.20081180425428974
NUM top50_share 0.42668091933225144
```

```python hide-code
print(tab_gpd[["threshold", "excesses", "xi", "scale"]].round(2).to_string(index=False))
```
<!--output-->
```text
 threshold  excesses   xi     scale
     30000       167 0.47  77945.91
     50000       128 0.39  98897.00
     75000       101 0.40 107026.44
    100000        91 0.66  72867.30
    150000        48 0.40 156753.45
    200000        34 0.27 217089.33
```

![Estimated tail index of the generalized Pareto distribution by threshold, with its 95% confidence interval obtained by resampling; the dashed line gives the value of the programmed Pareto tail.](figures/ch02-gpd.png)

We read three things. First, $\hat\xi$ varies from 0.27 to 0.66 depending on the threshold: **it does not clearly stabilize**. Next, the confidence interval at \$100,000 (with only 91 excesses) goes from 0.35 to 0.93: it contains the programmed value of 0.56, but also values for which even the mean would be almost infinite. Finally, the reason for this instability is instructive: the programmed bodily injury severity is a **mixture** of a lognormal (with a moderate tail) and a Pareto tail, so low thresholds mix two behaviors. No simple distribution fits, and the tail figures are irreducibly **uncertain**.

> ⚠️ **Beware of a precise tail index.** A $\hat\xi$ with three decimals is an illusion with about a hundred observations in the tail. A pricing conclusion must not depend on the second decimal: test the sensitivity (thresholds, intervals), and stay cautious about extreme quantiles.

**Why the tail matters so much.** The 91 claims above \$100,000 are only 1.6% of the claims, but **53% of the total cost**. The ten largest alone weigh 20% of the cost, the fifty largest 43%. The cost of an auto portfolio therefore depends on a handful of claims, whose severity is hard to know.

**Capping.** The common practice is **not to let these claims add noise to the tariff**: we cap each claim at a threshold $c$ (here \$100,000), we estimate the models on the capped amounts $\min(X,c)$, and we add a **large-claims charge** common to all contracts:
$$E[X]=E[\min(X,c)]+E[(X-c)_+],\qquad\text{charge}=\frac{\text{sum of the excesses over } c}{\text{total exposure}}.$$
We spread the unpredictable part evenly (it is mostly chance) and keep the segmentation for the ordinary part. We will use this in section 2.2. Reinsurance (chapter 6) is the other answer: transferring this tail to a third party.

### 2.1.6 The collective risk model: the portfolio's annual claims cost

Let us now rebuild the total cost $S=\sum_{k=1}^N X_k$ of a portfolio. A conditioning argument gives, under the independence assumptions of section 2.1.1:
$$E[S]=E[N]\,E[X],\qquad \mathrm{Var}(S)=E[N]\,\mathrm{Var}(X)+\mathrm{Var}(N)\,E[X]^2.$$

> 📐 **Proof.** Given $N=n$, $E[S\mid N=n]=nE[X]$ and $\mathrm{Var}(S\mid N=n)=n\mathrm{Var}(X)$. So $E[S]=E\bigl[E[S\mid N]\bigr]=E[N]E[X]$ and, by the law of total variance, $\mathrm{Var}(S)=E[N]\mathrm{Var}(X)+\mathrm{Var}(N)E[X]^2$. For a Poisson number, $\mathrm{Var}(N)=E[N]$ and $\mathrm{Var}(S)=E[N]\,E[X^2]$.

The first relation is the **pure premium equality** announced above: the mean cost is the product of the mean frequency and the mean severity (proved here, used in section 2.2). The second says that **the variance of the claims cost comes from two sources**: the variability of the amounts and that of the number of claims.

**Application to the year 2024.** The 2024 exposure is 32,081 years. With the estimated rate, the expected number of claims is 2,120. For the severity, we resample the observed amounts (restated in 2024 dollars). We simulate 2,000 years: the number of claims drawn from a Poisson, the amounts drawn with replacement.

```python hide
rng = np.random.default_rng(2024)
lam24 = lam_hat * pol.loc[pol["year"] == 2024, "exposure"].sum()
x = clm["adj"].values
NUM("expo24", pol.loc[pol["year"] == 2024, "exposure"].sum()); NUM("n24", lam24)
N = rng.poisson(lam24, 2000)
S = np.array([rng.choice(x, n).sum() for n in N])
m_f = lam24 * x.mean(); sd_f = np.sqrt(lam24 * np.mean(x ** 2))
NUM("S_mean_sim", S.mean() / 1e6); NUM("S_sd_sim", S.std() / 1e6); NUM("S_mean_f", m_f / 1e6); NUM("S_sd_f", sd_f / 1e6)
q995 = np.quantile(S, 0.995); NUM("S_q995", q995 / 1e6); NUM("S_q995_exc", (q995 - S.mean()) / 1e6)
NUM("S_q995_sd", (q995 - S.mean()) / S.std())
obs24 = clm.loc[clm["year"] == 2024, "amount"].sum()
NUM("S_obs24", obs24 / 1e6); NUM("S_z24", abs(obs24 - S.mean()) / S.std())
by_year = []
for a in (2022, 2023, 2024):
    e_a = pol.loc[pol["year"] == a, "exposure"].sum()
    expected = lam_hat * e_a * x.mean()
    observed = clm.loc[clm["year"] == a, "adj"].sum()
    by_year.append((a, expected / 1e6, observed / 1e6))
tab_yr = pd.DataFrame(by_year, columns=["year", "expected (million, 2024 $)", "observed (million, 2024 $)"])
NUM("yr_exp3", tab_yr.iloc[:, 1].sum()); NUM("yr_obs3", tab_yr.iloc[:, 2].sum())
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.hist(S / 1e6, bins=40, color=BLUE, alpha=0.75)
ax.axvline(S.mean() / 1e6, color=INK, lw=1.2); ax.text(S.mean() / 1e6, ax.get_ylim()[1] * 0.97, " mean", fontsize=9, va="top")
ax.axvline(q995 / 1e6, color=RED, lw=1.5); ax.text(q995 / 1e6, ax.get_ylim()[1] * 0.97, " 99.5% quantile", color=RED, fontsize=9, va="top")
ax.axvline(obs24 / 1e6, color=ORANGE, lw=1.5, ls="--"); ax.text(obs24 / 1e6, ax.get_ylim()[1] * 0.8, "observed 2024 ", color=ORANGE, fontsize=9, ha="right")
ax.set_xlabel("annual claims cost of the portfolio ($ million)"); ax.set_ylabel("number of simulated years")
ax.set_title("2,000 simulated years for 2024")
fig.tight_layout(); fig.savefig("figures/ch02-annual-cost.png", dpi=200, bbox_inches="tight"); plt.close(fig)
```
<!--output-->
```text
NUM expo24 32080.943
NUM n24 2119.6756422932062
NUM S_mean_sim 17.103123628898405
NUM S_sd_sim 2.4302163147125864
NUM S_mean_f 17.026841742422143
NUM S_sd_f 2.426673112827197
NUM S_q995 23.877339181743995
NUM S_q995_exc 6.77421555284559
NUM S_q995_sd 2.7874948875268144
NUM S_obs24 13.713928
NUM S_z24 1.3946065658353684
NUM yr_exp3 45.96344200320001
NUM yr_obs3 45.9634420032
```

![Distribution of the portfolio's annual claims cost obtained by simulating 2,000 years (Poisson number of claims, amounts drawn from the history); the red line is the 99.5% quantile, the dashed orange line the claims cost actually observed in 2024.](figures/ch02-annual-cost.png)

The simulation gives a mean claims cost of \$17.1M and a standard deviation of \$2.43M; the closed-form formulas give \$17.0M and \$2.43M, an agreement that validates both. The **99.5% quantile** of the annual claims cost is \$23.9M, or \$6.8M above the mean (2.8 standard deviations). This is exactly the kind of figure that Solvency regulation asks for (chapter 4, section 4.2).

The claims cost actually observed in 2024 is \$13.7M (in current dollars): 1.4 standard deviations **below** the simulated mean. This is not necessarily a model error: it is a year when the tail hardly showed up. The table compares, year by year, the claims cost expected with the mean rate and the mean severity (all in 2024 dollars) and the observed one.

```python hide-code
print(tab_yr.round(1).to_string(index=False))
```
<!--output-->
```text
 year  expected (million, 2024 $)  observed (million, 2024 $)
 2022                        13.9                        15.3
 2023                        15.0                        17.0
 2024                        17.0                        13.7
```

The first two years exceed the expected cost, the last one is well below it, and over the three years the gaps cancel out exactly: \$46.0M observed for \$46.0M expected. This equality validates nothing, it holds **by construction** (the mean rate and the mean severity are computed on these same three years). What the table does show is a **highly variable** annual claims cost, which the standard deviation of \$2.4M already told us.

> ⚠️ **What this simulation assumes.** Three things, all debatable: (1) the amounts are drawn from the 5,722 observed claims, so **the tail beyond the observed maximum does not exist** in the simulation (and that is precisely where the extreme quantiles live); (2) the number of claims is pure Poisson, without the overdispersion of section 2.1.3 or any correlation between contracts (a storm, an epidemic); (3) the amounts are independent of the number. The 99.5% quantile estimated here is therefore a **plausible floor**, not a figure that is reliable to the nearest dollar.

### 2.1.7 The programmed parameters, revealed at last

| Quantity | Programmed truth | Estimate |
|---|---|---|
| Mean annual frequency | about 6.5% | 6.61% |
| Variance of the heterogeneity $\alpha$ | 0.4 | 0.47 (standard error 0.09) |
| Gamma shape (property damage) | 2.5 | 2.34 |
| Effect of power on severity | 0.05 | 0.050 |
| Annual cost inflation | 4% | 4.4% |
| Bodily injury tail index | 0.56 | 0.66 at \$100,000 (from 0.35 to 0.93) |

Everything is recovered up to estimation error, **except what is fragile by nature**: the heterogeneity and the tail index. This is a lesson in method: the parameters of the core of a distribution are easy to recover with little data; those of a tail or of an unobserved variance need much more.

> ✅ **Key takeaways.**
> - The cost of a contract is $S=\sum_{k\le N}X_k$; its mean is the product of the **mean frequency** and the **mean severity**.
> - Frequency is estimated by **claims over exposure**; the denominator is never the number of contracts.
> - The Poisson distribution forces $\mathrm{Var}=\text{mean}$; unobserved heterogeneity gives a **negative binomial** ($\mathrm{Var}=\mu+\alpha\mu^2$), visible mostly in the tails.
> - Severity is asymmetric: property damage claims are described by a **Gamma**, large claims by a **generalized Pareto distribution** whose tail index is **uncertain**; we **cap** the claims and add a large-claims charge.
> - The **collective risk model** rebuilds the annual claims cost; its 99.5% quantile is the figure the regulation expects, and it is fragile.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.3 and exercises 2.1 to 2.3 (counting and exposure, negative binomial, tail and capping, collective risk model).
