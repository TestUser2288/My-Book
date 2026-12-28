# Chapter 2: Actuarial Modeling

> "Selling a promise before knowing what it will cost: that is the trade."

A mutual insurer sells, today, a coverage whose cost will only be known in several months, sometimes in several years. Yet it must set **the price** of that coverage (pricing), and then **put aside the money** that claims which have already happened will still cost (reserving). These two decisions rest on statistical models, and they have no exact equivalent in the bank of the previous chapter: the insurer *inverts the production cycle*. It collects first and pays later, and the gap between the two is a **risk** that it has to measure.

This chapter is the technical heart of the volume for anyone who works in insurance. It takes tools you already know (the generalized linear models of Volume II, the out-of-time validation of Volume III) and gives them their professional vocabulary: frequency, severity, pure premium, loadings, development triangle, reserve. It rests on one guiding idea: **an insurance model is never judged on its likelihood, but on what happens the following year**. Since the data are simulated, we will even have the rare luxury of comparing our estimates with the **programmed truth**.

## The path of this chapter

- **2.1 Frequency and severity models**: we split the cost of a contract into a *number* of claims and an *amount* per claim; we learn to count (Poisson, negative binomial), to describe heavy-tailed amounts (Gamma, generalized Pareto) and to rebuild the annual claims cost of a portfolio (collective risk model).
- **2.2 Pricing and building the tariff**: from the pure premium to the commercial tariff; two models (frequency × severity) or a single one (Tweedie); validation on a year that was not used; what a tariff that is too coarse costs (adverse selection).
- **2.3 Claims reserving**: the development triangle, the *chain ladder* method, the tail, and how to judge a reserve *in hindsight*.
- **➕ 2.4 Pricing GLMs and credibility theory**: under the hood of the GLM (deviance, tests, splines, regularization), Bühlmann–Straub credibility, comparison with boosting.
- **➕ 2.5 Chain ladder, Bornhuetter–Ferguson, Mack, bootstrap**: four ways to estimate a reserve *and its uncertainty*, and what makes them fail.
- **➕ 2.6 Health insurance**: costs, adverse selection, moral hazard, morbidity table.

Sections 2.4 to 2.6 are **optional**: they go deeper, but nothing later depends on them. Chapter 6 (reinsurance) takes up the heavy-tailed severity of section 2.1; chapter 3 (risk measures) and chapter 4 (Solvency) take up the quantiles of the annual claims cost.

## The data of this chapter

> 📦 **Data (simulated).** Four datasets, made by `build/risk_data5.py` with fixed seeds. **Nothing is real**: the mutual insurer, its policyholders and their claims are fictional, and that is what allows us to reveal the programmed parameters at the end of each study.
> - `auto_policies.csv`: 100,000 *policy-year* rows (2022 to 2024), with the exposure (fraction of the year covered), the driver (age), the vehicle (age, power), the zone ("Zone A" to "Zone F"), the bonus-malus, the use, the fuel and the number of claims.
> - `auto_claims.csv`: the 5,722 corresponding claims, property damage (90%) or bodily injury (10%), with their amounts.
> - `triangle_liability.csv`, `triangle_property.csv`, `triangle_shock.csv`: three payment triangles (ten accident years), with their `*_truth.csv` files that contain the actual **future** payments.
> - `health_members.csv`: 39,112 *member-year* rows with the costs by item (section 2.6).

We will follow a simple rule for pricing: **we estimate on 2022 and 2023, we judge on 2024**. Amounts are **restated in 2024 dollars** whenever we compare years with each other (cost inflation is about 4% per year).


## One reading rule for the whole chapter

In this volume, **a model figure is never given alone**: it comes with its uncertainty, or with a comparison to the truth when we have it. This has been the common thread of the series since Volume III (rigorous evaluation), and it matters even more here: a tariff or a reserve commits money, and the gap between a *precise* figure and a *correct* figure has to be paid for.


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

```text
           observed  Poisson  negative binomial
0             94559  94471.3            94556.0
1              5168   5340.7             5180.0
2               265    183.1              250.9
3 or more         8      5.0               13.1
```


The table compares, among 100,000 contracts, the number of contracts with 0, 1, 2 or 3 or more claims with what each model predicts (using the means fitted contract by contract): Poisson predicts 183.1 contracts with two claims, the negative binomial 250.9, and we observe 265. For three claims or more: 5.0, 13.1 and 8 observed. The gaps are modest in absolute value but systematic: **Poisson underestimates the contracts with multiple claims**, and the negative binomial catches up with them.

> 🧪 **Excess zeros?** People sometimes think of "zero-inflated" models when there are many contracts without a claim. Here the table shows that the zeros are correctly predicted by both distributions (the mass at zero comes from the low claim rate, not from a population of "immune" contracts). A zero-inflated model would have added nothing. Keep it for the cases where the diagnosis justifies it (Volume II, section 2.6).

### 2.1.4 Severity: very asymmetric amounts

Let us move on to the amounts. The claims here are of two kinds: **property damage** (a car body) and **bodily injury** (an injured person). The table, in 2024 dollars, gives the count, the mean, the median and the maximum of each type.

```text
          count   mean  median  maximum
type                                   
bodily      576  55383   10315  2576725
property   5146   2733    2338    16694
```

Two sentences sum up the table. **For property damage**, the mean and the median are close (\$2,733 and \$2,338): the distribution is moderately asymmetric. **For bodily injury**, the mean (\$55,383) is **more than five times the median** (\$10,315): a few enormous claims pull the mean upward, up to \$2,576,725 for the largest one. In such a case, **the mean is unstable**: removing the costliest claim of a year moves it by several percent.


The **Gamma** distribution suits property damage claims well: it is positive and asymmetric, and with mean $\mu$ and shape $k$ its variance is $\mu^2/k$, hence a constant **coefficient of variation** $1/\sqrt k$. A Gamma whose mean depends on the variables is precisely the generalized linear model for severity (section 2.2). On the property damage claims, the estimated shape is $\hat k=2.34$ (coefficient of variation 0.65); the programmed shape is 2.5. The coefficient of power is 0.050 (programmed value: 0.05) and the estimated inflation reaches 4.4% per year (programmed value: 4%).

For bodily injury claims, no usual distribution holds from one end to the other: the body of the distribution looks like a lognormal, but the large amounts stretch much further than a lognormal allows. Two tools describe this behavior.

**The chart of the amounts on a logarithmic scale** shows the two populations: property damage claims concentrate between \$1,000 and \$10,000, bodily injury claims spread from a few dozen dollars to several million.

**The mean excess function** $e(u)=E[X-u\mid X>u]$ measures, for a threshold $u$, what we lose *on average beyond the threshold*. For a **light-tailed** distribution (exponential, Gamma), $e(u)$ becomes constant or decreases; for a **heavy-tailed** distribution of the Pareto type, $e(u)$ **increases with $u$**. The empirical version, computed on all claims, clearly increases: at $u=10{,}000$ dollars, a claim that exceeds this threshold exceeds it by \$88,264 on average; at $u=100{,}000$ dollars, by \$170,057.


![Left: density of the amounts (logarithmic scale) of property damage and bodily injury claims, in 2024 dollars. Right: empirical mean excess function; its growth indicates a heavy tail.](figures/ch02-severity.png)

### 2.1.5 The tail: threshold, generalized Pareto distribution and large claims

When large claims dominate, we model them separately. The **Pickands–Balkema–de Haan** theorem (Volume II, section 6.5) says that, for almost any distribution, the excesses over a high enough threshold $u$ approximately follow a **generalized Pareto distribution** (GPD):
$$P(X-u>y\mid X>u)=\Bigl(1+\xi\,\frac{y}{\sigma}\Bigr)^{-1/\xi},\qquad y>0,$$
with a **tail index** $\xi>0$ for a heavy tail. The index $\xi$ controls everything: moments of order $m$ exist only if $\xi<1/m$. With $\xi>0.5$, **the variance is infinite**; with $\xi>1$, so is the mean. The programmed severity contains a Pareto tail with exponent $\alpha=1.8$, that is $\xi=1/\alpha\approx0.56$: in theory, then, the variance of these claims is infinite. We know it here only because we programmed it ourselves.

It remains to choose **the threshold**, a classic compromise: too low, and the GPD model fits badly (bias); too high, and too few excesses are left (variance). So we fit the GPD for several thresholds and see whether $\hat\xi$ **stabilizes**.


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


![Distribution of the portfolio's annual claims cost obtained by simulating 2,000 years (Poisson number of claims, amounts drawn from the history); the red line is the 99.5% quantile, the dashed orange line the claims cost actually observed in 2024.](figures/ch02-annual-cost.png)

The simulation gives a mean claims cost of \$17.1M and a standard deviation of \$2.43M; the closed-form formulas give \$17.0M and \$2.43M, an agreement that validates both. The **99.5% quantile** of the annual claims cost is \$23.9M, or \$6.8M above the mean (2.8 standard deviations). This is exactly the kind of figure that Solvency regulation asks for (chapter 4, section 4.2).

The claims cost actually observed in 2024 is \$13.7M (in current dollars): 1.4 standard deviations **below** the simulated mean. This is not necessarily a model error: it is a year when the tail hardly showed up. The table compares, year by year, the claims cost expected with the mean rate and the mean severity (all in 2024 dollars) and the observed one.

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


## 2.2 Pricing and building the tariff

Pricing means answering a question that looks simple: **how much should we charge this contract so that, on average, the mutual insurer covers its claims, its expenses and its margin?** The difficulty is that "this contract" has never existed before: we only know similar contracts, observed in the past. This section builds a tariff in three steps: a **pure premium** (the expected mean cost), the **loadings** that turn it into a price, then a **validation** on a year that the models have not seen.

### 2.2.1 The pure premium

The **pure premium** of a contract with characteristics $x$ is the expected value of its annual cost: $\pi(x)=E[S\mid x]$. Taking the result of section 2.1.6 *for a given $x$*, and assuming that frequency and amounts are independent given $x$,
$$\pi(x)=\underbrace{E[N\mid x]}_{\text{frequency}}\times\underbrace{E[X\mid x]}_{\text{mean severity}}.$$

**Worked by hand.** Two segments with equal exposure.

| Segment | Annual frequency | Mean severity (\$) | Pure premium (\$) |
|---|---|---|---|
| Young drivers | 10% | 2,500 | $0.10\times2{,}500=250$ |
| Other drivers | 5% | 2,400 | $0.05\times2{,}400=120$ |

The young segment costs more than twice as much, **almost entirely because of the frequency**; its severity is barely higher. This decomposition is precious: it says *why* a segment is expensive, and therefore which explanatory variable does what. The price of a contract is thus a **multiplicative mechanism**: we start from a base cost and multiply it by **relativities** (young: ×1.9; expensive zone: ×1.4; and so on). This is exactly the structure of a generalized linear model with a log link.

> ⚠️ **Frequency–severity independence is an assumption.** It holds fairly well for auto property damage; it holds less well when the same factors act on both (high power increases both the number and the seriousness of accidents), which we handle by putting the variables in both models. For coverages where one claim leads to others (natural catastrophes), it is plainly false.

### 2.2.2 Two generalized linear models, one tariff


**Frequency.** We fit a Poisson model with a log link and the exposure as an offset (Volume II, section 2.3), on the years 2022 and 2023:

```python
formula = ("n_claims ~ C(age_class, Treatment('40-49')) + power + C(zone, Treatment('Zone C'))"
           " + bonus_malus + C(use) + C(fuel) + vehicle_age")
freq = smf.glm(formula, tr, family=sm.families.Poisson(), offset=np.log(tr["exposure"])).fit()
```

The coefficients, once exponentiated, are **relativities**: $e^{\beta}=1.35$ for zone F, for example, would mean that, all else being equal, a zone F contract produces 35% more claims than a zone C contract (the reference). Since the truth is known, let us compare them (the interval is at 95%):


```text
                            estimate    low   high  truth
relativity                                               
zone A (ref.: zone C)          0.891  0.787  1.008  0.819
zone D                         1.096  0.993  1.210  1.083
zone E                         1.338  1.206  1.485  1.197
zone F                         1.377  1.223  1.549  1.350
age 18-24 (ref.: 40-49)        1.923  1.703  2.171  1.733
power, per level               1.058  1.039  1.078  1.041
bonus-malus, per 10 points     1.067  1.041  1.092  1.062
professional use               1.153  1.054  1.261  1.105
```

Out of 8 relativities compared, 7 have their programmed value inside the 95% confidence interval, which is about what we expect (one in twenty can fall outside by chance). The one furthest off is zone E (1.34 estimated, 1.20 programmed). But a tariff is not a collection of separate coefficients: the variables are **correlated** (young drivers have a higher bonus-malus), and the coefficients only make sense when read together.

**Severity.** Property damage and bodily injury claims do not have the same factors, so we separate them. For **property damage**, a Gamma GLM with a log link; for **bodily injury**, too few (362 over 2022–2023) and too scattered to be segmented, we use a single mean after capping at \$100,000. The **mean severity** of a contract is then the mixture
$$E[X\mid x]=(1-q)\,\mu_{\text{prop}}(x)+q\,m_{\text{bod}},$$
where $q=10.1$% is the share of bodily injury claims and $m_{\text{bod}}=29{,}686$ dollars their capped mean. To this we add the **large-claims charge** of section 2.1.5: \$234 per year of exposure, the same for everyone.

```python
prop_tr = st[st["type"] == "property"]                    # property damage claims of 2022-2023, in 2024 dollars
sev = smf.glm("adj ~ power + C(zone, Treatment('Zone C'))", prop_tr,
              family=sm.families.Gamma(sm.families.links.Log())).fit(scale="X2")
```


For power, the estimated severity coefficient is 0.050 per level (0.05 programmed), and the zone relativities of severity are, for the expensive zones, **weaker** than those of frequency: the zone acts mostly on the probability of having a claim, less on its cost.

On the 2024 contracts, the predicted annual pure premium is \$591 on average. It goes from \$446 (5th percentile) to \$855 (95th percentile), a ratio of 1.9 between the most expensive 5% of contracts and the cheapest 5%.


### 2.2.3 A single model: the Tweedie distribution

We can also model the cost per unit of exposure **directly**. The **Tweedie** distribution with parameter $p\in(1,2)$ is that of a **compound Poisson with Gamma amounts**: a mass at zero (no claim), then a continuous positive part. Its variance is $\mathrm{Var}(Y)=\phi\,\mu^{p}$, and for a Poisson frequency with Gamma amounts of shape $k$, it can be shown that $p=(k+2)/(k+1)$: the more dispersed the amounts (small shape), the closer $p$ is to 2. This is the subject of section 2.6 of Volume II. On our capped data, the coefficient of variation of the amounts corresponds to $p\approx1.87$.

```python
cost = cost_by_policy(tr, st[["policy_id"]].assign(amount=st["adj_cap"].values))      # capped cost per policy
cost["pp"] = cost["cost"] / cost["exposure"]
tw = smf.glm(formula.replace("n_claims", "pp"), cost, family=sm.families.Tweedie(var_power=1.5, link=sm.families.links.Log()),
             freq_weights=cost["exposure"]).fit()
```


The two approaches are **different models of the same object**: one decomposes (two GLMs, two readable sets of relativities), the other is direct (a single set of relativities, fewer parameters). On 2024, their pure premiums have a correlation of 0.871 and their ranking powers are equivalent (Gini indices of section 2.2.5). In practice we prefer the **decomposition**, because it lets us understand, explain to a regulator or a broker, and correct the frequency trend and the severity trend separately (section 2.2.7).

> 🧪 **Choosing $p$.** $p$ is chosen by profile likelihood or by validation. A sensitivity test on $p\in\{1.3,\,1.5,\,1.7\}$ shows that the ranking of the contracts varies very little: what counts is the **form** of the mean (the relativities), not the exact form of the variance.

### 2.2.4 From the pure tariff to the commercial tariff

The pure premium only pays for the claims. The price must also cover **fixed expenses per contract** $F$ (administration, underwriting), **expenses proportional to the price** (distribution commissions, taxes, a fraction $\tau$ of the premium) and a **margin** for risk and profit ($m$, also proportional). The commercial price $P$ satisfies
$$P=\pi+F+\tau P+mP\quad\Longrightarrow\quad P=\frac{\pi+F}{1-\tau-m}.$$
With a mean pure premium $\pi=591.4$ dollars, fixed expenses of \$45, 12% of commissions and taxes and a 4% margin, the mean price is $P=(591.4+45)/(1-0.16)\approx758$ dollars. The expected **loss ratio** is then $\pi/P\approx78$%; the rest pays for the expenses and the margin. A tariff whose loss ratio drifts upward, year after year, is a tariff in trouble, even if the result stays positive.


Here are three profiles, from the riskiest to the least risky, priced with the two models:

```text
                 profile  frequency  severity ($)  pure premium ($)  price ($)
 young, zone F, powerful      0.184        5894.0            1319.0       1625
age 45, zone C, standard      0.051        5393.0             508.0        660
  age 72, zone A, hybrid      0.046        4901.0             460.0        600
```

The young driver's price is \$1,624 and that of the 72-year-old driver in zone A \$601 (before rounding): a ratio of 2.7. This ratio comes from the **product of several relativities**: it is the subject of every commercial discussion.


**The structure of the tariff.** A commercial tariff is not the raw output of the model: we **round** (to the nearest \$5), we **smooth** the relativities so that they are monotonic and readable, we **cap** some of them (a young driver will not officially pay 1.9 times as much as a reference driver if the market will not bear it) and we **rebalance** to keep the same mean premium. Each constraint has a cost, often somewhere other than where we look for it. For example, capping the relativity of the 18-24 age class at 1.5 (it is estimated at 1.92) leaves the ranking power almost intact (the pricing Gini goes from 0.178 to 0.177), but forces us to raise all prices by 2.0% to keep the same premium income. This class is only 8% of the exposure: the other drivers **subsidize** the young ones. It is a legitimate commercial choice, but it is a **choice**, whose price can be measured, and which exposes the insurer to adverse selection (section 2.2.6): a competitor that does not cap will attract the overcharged 45-year-old drivers.

### 2.2.5 Validating a tariff out of time

A tariff is judged on contracts and a year that it **has not seen**. We estimated on 2022–2023; we look at 2024. Two tools, linked to what Volume III presented for discrimination and calibration (Volume III, sections 5.1 and 5.2).

**The ordered Lorenz curve and the pricing Gini index.** We sort the contracts from the cheapest to the most expensive according to the tariff, then plot the cumulative share of the **cost actually observed** against the cumulative share of the exposure. A tariff with no ranking power gives the diagonal (the cheapest 50% cost 50% of the total); a good tariff gives a curve below the diagonal (the cheapest 50% cost only, say, 35% of the total). The Gini index is twice the area between the diagonal and the curve: 0 for a blind tariff, larger and larger as the tariff ranks better.


![Left: ordered Lorenz curves of three tariffs on 2024 (the lower the curve, the better the tariff ranks the contracts). Right: predicted and observed capped cost by tenth of the exposure, for the full tariff.](figures/ch02-lorenz.png)

The 2024 Gini indices are 0.02 for the flat tariff, 0.10 for the under-segmented tariff (no age, no zone), 0.18 for the full tariff and 0.17 for the Tweedie. But **a Gini is a noisy statistic**, and this is the point people forget most often: a **random** tariff has a Gini of zero *on average*, with a standard deviation of 0.036 from one draw to the next on these 37,000 contracts. The difference between the full tariff and the flat tariff is 0.16 (0.19 on average over the resamples), with a 95% confidence interval from 0.08 to 0.28 (resampling the contracts): it is **real**. Between the full tariff and the Tweedie, on the other hand, the difference is smaller than the noise: a single year cannot separate them.

**Reading by tenths.** The chart on the right compares, for each tenth of the exposure, the predicted capped cost and the observed cost. The cheapest tenth is predicted at \$208 per year of exposure against \$247 observed; the most expensive at \$675 against \$653. The **ranking** is good (the observed cost grows roughly with the predicted cost). The overall **level** is well calibrated on the capped part: \$343 observed per year of exposure against \$357 predicted, a gap of 4%, within the noise of one year. The gap lies elsewhere: the part of the claims above \$100,000 cost only \$85 per year of exposure in 2024, against a planned charge of \$234. This is the same mild year as in section 2.1.6.

> ⚠️ **One year does not validate a tariff.** With a single test year, the frequency has a standard error of about 2%, and the severity of 10% to 20% because of the tail. Actuaries therefore validate over several rolling years, look at the **ranking** (Gini, tenths) more than at the **level** (which is reset every year with an overall adjustment factor), and keep a history of the gaps between expected and observed.

### 2.2.6 Adverse selection: what a tariff that is too coarse costs

Why look for a finer tariff, if the flat tariff "balances" on average? Because **the market competes with you**: if an insurer offers a finer tariff, it charges the good risks less, they move to it, and it leaves the first insurer with the bad risks and a mean premium that has become insufficient. This is **adverse selection** (the vocabulary is Akerlof's): the selection we suffer because we do not do it ourselves.

Let us simulate it on 2024. A competitor applies the **full tariff**; our mutual insurer applies either a flat tariff or the under-segmented one. **A policyholder stays with us if our price is lower than or equal to the competitor's**, and leaves otherwise (this is an extreme rule: there is no inertia and no loyalty). We set the large-claims charge at its planned level, to measure only the effect of the segmentation.


```text
                           tariff  share kept  loss ratio before  loss ratio after
                      flat tariff       0.375              0.975             1.145
under-segmented (no age, no zone)       0.398              0.980             1.164
```

With the flat tariff, the mutual insurer keeps only 38% of its exposure (the riskiest contracts, for which the competitor is more expensive than we are) and its loss ratio goes from 97% to 114%: **it loses money on the contracts it keeps, taken together**. The under-segmented tariff does no better: 40% of the exposure kept and a ratio of 116%. The mechanism is a vicious circle: prices would have to go up, which drives away more good risks, until only the bad ones are left.

> ⚠️ **The limits of the simulation.** The competitor here applies a tariff estimated *on the same data* (so it knows the same relativities: this is the least favorable case); policyholders do not compare every price; in practice, inertia and switching costs protect a large part of the portfolio. The order of magnitude is nevertheless the one found in very competitive markets (online comparison sites). The lesson remains: **a tariff coarser than the market's is not neutral.**

### 2.2.7 Inflation, fairness and limits

**The trend.** We price for the *coming* year with data from the past, so we must **project** the frequency and the severity. The cost inflation, estimated above at 4.4% per year (programmed: 4%), means that a tariff built on 2022–2023 underestimates 2025 by about 2.5 years of trend (from the middle of the observation period to the middle of 2025), or about 11% if we do not correct it. Hence the systematic restatement of the amounts and the adjustment of the tariff by a **trend factor**; for the frequency, the trend can also be read over time (here, stable around 6.6%).


**Fairness.** A pricing variable is **justified** when it explains the risk, but it can also *stand in* for a characteristic that the law forbids using or that society finds unacceptable (in several countries, variables such as sex or certain origins cannot be used in a tariff). The **zone** can thus hide a socio-economic factor; **age** is sometimes limited by law. Two principles to know. First, **removing the variable does not remove the discrimination** if other correlated variables rebuild it. Second, the difference in price must be **based on a demonstrable and proportionate difference in risk**. Volume III (section 5.4) gives the measuring tools; the decision itself belongs to the insurer, its regulator and the law. The rules vary from one country to another: this chapter does not say what is allowed, it says what must be checked.

**The limits of what we have done.** Three years of simulated data; a single portfolio; no **lapses** (a tariff changes the portfolio that pays it); no **reinsurance** (chapter 6); no **safety margin** for parameter uncertainty; a segmentation by GLM, which section 2.4 compares with boosting. A real tariff is a project of several months; this one is its framework.

> ✅ **Key takeaways.**
> - The **pure premium** is $E[N\mid x]\times E[X\mid x]$; the commercial price is $(\pi+F)/(1-\tau-m)$.
> - We model **frequency** (Poisson, exposure as an offset) and **severity** (Gamma on the capped amounts, large-claims charge) separately, or the cost directly (**Tweedie**); we prefer the decomposition, which is more readable.
> - A tariff is **validated out of time** with the ordered Lorenz curve, the pricing Gini and the reading by tenths; **a Gini alone is meaningless without its interval**.
> - A tariff that is too coarse suffers **adverse selection**: the better-segmented competitor leaves it the bad risks.
> - Capping, rounding and rebalancing have a **measurable cost**; sensitive variables and their proxies call for thinking about fairness.

> 📒 **Practice.** Workbook, chapter 2: applications 2.4 and 2.5 and exercises 2.4 to 2.6 (frequency and severity GLMs, pure premium, loadings, validation by Gini and adverse selection).


## 2.3 Claims reserving

Pricing sets the price of a risk *before* it materializes. Reserving deals with what has **already** happened but is not yet fully paid: a December accident, reported in January, settled over three years after expert reports and appeals. At the end of each financial year, the mutual insurer must record among its liabilities an estimate of these future payments, the **claims reserve** (or outstanding claims provision). It is often the largest item on its balance sheet, and the one with the greatest uncertainty.

### 2.3.1 Why reserve, and what do we reserve for?

A claim goes through several states: it occurs, it is **reported** (sometimes months later), it is assessed by a claims handler (a **case reserve**), then paid in one or several installments, sometimes after being reopened. At a given date, the claims that have occurred fall into three groups:

- claims **reported and open** (we know they exist, not their final cost);
- claims **incurred but not reported** (**IBNR**);
- claims **reported whose final cost will turn out higher or lower than the case estimate** (the "IBNER", *incurred but not enough reported*).

The reserve covers all three. It is not an accounting fact that we would simply record: it is an **estimate**. Under-reserving gives flattering results today that are paid for tomorrow (and sometimes makes insurers disappear); over-reserving ties up capital and distorts prices. Hence the importance of measuring it **with its uncertainty** (section 2.5) and of judging it **in hindsight**: the day the claims are settled, we know whether the reserve was sufficient (favorable or adverse development).

### 2.3.2 The development triangle

We group the claims by **accident year** and follow their cumulative payments year after year: the **development delay** $j$ is 0 in the accident year, 1 the following year, and so on. The data form a **triangle**: at the end of 2024, the 2015 claims have ten years of history (delays 0 to 9), those of 2024 only one (delay 0). The part of the square below the diagonal is **the future**: that is what we have to estimate.

We write $C_{i,j}$ for the **cumulative payment** of accident year $i$ at delay $j$. Here is our liability triangle (a coverage that develops slowly), in millions of dollars:


```text
        0     1     2     3     4     5     6     7     8     9
2015  5.6  14.2  22.6  29.6  35.7  40.3  43.7  45.3  46.9  47.7
2016  6.5  15.7  25.7  34.0  41.4  46.6  50.4  52.7  54.7      
2017  6.9  17.5  28.3  36.2  43.3  48.4  53.2  55.7            
2018  5.6  15.6  26.0  33.7  40.6  46.2  50.1                  
2019  7.0  18.2  29.1  37.7  45.1  51.2                        
2020  9.2  22.3  35.2  45.8  55.6                              
2021  8.1  19.9  32.7  43.2                                    
2022  8.1  20.3  32.2                                          
2023  9.7  24.2                                                
2024  9.1                                                      
```

Each row reads from left to right: for the year 2015, \$5.6M was paid in the first year, then a cumulative \$14.2M after two years, and so on up to \$47.7M. The **upper triangle** is known; the **lower triangle** is empty, and it is what makes up the reserve to be set aside.


> ⚠️ **Reading the diagonals.** A diagonal of the triangle is a **calendar year**: the lowest diagonal contains the 2024 payments, all accident years together. An event that affects all the payments of one year (an upward revision of compensation, a faster settlement process) shows up on **a diagonal**, not on a row or a column. This point will be crucial in section 2.5.

### 2.3.3 The chain ladder method

The most widespread method is the *chain ladder*. Its idea fits in one sentence: **past years show how payments accumulate from one delay to the next, and recent years will follow the same pattern.**

For each delay $j$, we measure the **development factor**: the ratio of the sum of the cumulative payments at delay $j+1$ to the sum at delay $j$, computed over the years where both are known:
$$\hat f_j=\frac{\sum_{i}C_{i,j+1}}{\sum_{i}C_{i,j}}.$$
Then we **extend** each row by multiplying its last known cumulative payment by the remaining factors: $\hat C_{i,J}=C_{i,\,I-i}\prod_{j=I-i}^{J-1}\hat f_j$. The reserve of year $i$ is the **estimated ultimate** minus the cumulative amount already paid.

> 📐 **Why this average?** Mack (1993) formulates the chain ladder with three assumptions: (1) the accident years are independent; (2) $E[C_{i,j+1}\mid C_{i,0},\dots,C_{i,j}]=f_j\,C_{i,j}$; (3) $\mathrm{Var}(C_{i,j+1}\mid\cdot)=\sigma_j^2\,C_{i,j}$. Under these assumptions, the estimator $\hat f_j$ above is the **weighted least squares** solution: it minimizes $\sum_i C_{i,j}\bigl(C_{i,j+1}/C_{i,j}-f\bigr)^2$. Differentiating, $\sum_i C_{i,j}\bigl(C_{i,j+1}/C_{i,j}-f\bigr)=\sum_i C_{i,j+1}-f\sum_iC_{i,j}=0$, hence $f=\sum_iC_{i,j+1}/\sum_iC_{i,j}$. The average is **weighted by volume**: large years count more than small ones.

**Worked by hand.** A triangle with four years, in thousands of dollars.

| Year | Delay 0 | Delay 1 | Delay 2 | Delay 3 |
|---|---|---|---|---|
| 1 | 100 | 150 | 165 | 170 |
| 2 | 110 | 168 | 185 | |
| 3 | 120 | 185 | | |
| 4 | 130 | | | |

Factors: $\hat f_0=(150+168+185)/(100+110+120)=503/330=1.524$; $\hat f_1=(165+185)/(150+168)=350/318=1.101$; $\hat f_2=170/165=1.030$. Year 4, paid 130 at delay 0, is extended to $130\times1.524\times1.101\times1.030=224.7$; its reserve is therefore $224.7-130=94.7$. Year 3 is extended from 185 to $209.8$ (reserve 24.8), year 2 from 185 to $190.6$ (reserve 5.6). The total reserve is 125.1 thousand dollars, three quarters of which comes from the last year: **recent years, which have developed little, carry almost all the uncertainty**.


Let us apply it to the liability triangle. One call is enough:

```python
f = chain_ladder_factors(C_li)              # development factors f_0, ..., f_8
Cp, ult = project(C_li, f)                  # completed triangle, ultimate of each year
```


The factors go from $\hat f_0=2.52$ (between the first and the second delay, payments are multiplied by 2.52) to $\hat f_8=1.017$ (between the ninth and the tenth, they grow by less than 2%). Their product, 8.6, says that an accident year is paid only about 12% of its ultimate at the end of its first year. The estimated ultimate of the last year is therefore 8.6 times its initial payment. The total estimated reserve is **\$230.2M**, of which 56% is for the last two accident years: compared with a total of \$423.7M paid to date, the reserve amounts to 54%.


### 2.3.4 The development tail

Our triangle stops at delay 9, but liability claims are still being settled well after ten years: a small percentage remains to be paid for **every** year, even the oldest. The chain ladder "as is" gives a **zero** reserve for the year 2015, which is wrong: the triangle simply does not contain the information about what happens after delay 9. We add a **tail factor** $f_{\text{tail}}$ that multiplies all the ultimates. It cannot be read in the data; it has to be **chosen**.

There are three ways to do so. (1) **Add nothing** ($f_{\text{tail}}=1$), valid only for a coverage that develops quickly. (2) **Extrapolate** the decay of the factors: we observe that $\hat f_j-1$ decreases roughly geometrically with $j$, we fit $\ln(\hat f_j-1)=a+bj$ on the last delays and extend it. (3) **Import** a value from an external source (a longer triangle, a market benchmark, an industry study).


Extrapolation (2) gives a tail factor of 1.029 here, with $\hat f_j-1$ multiplied by 0.61 from one delay to the next. With this factor, the reserve goes from \$230.2M (no tail) to \$249.3M. **The difference, \$19.2M, is several times larger than the statistical estimation error of the triangle** (about \$5.4M, section 2.5). A change of one percentage point in the tail factor moves the reserve by \$6.5M: this is typically where the actuary's judgment comes in, and where a "cautious" and an "optimistic" actuary differ the most.


### 2.3.5 Judging reserves in hindsight

Since the triangle is simulated, we have what reality refuses: **the actual future payments** (the full square). So we can do what every insurer does, ten years late: compare the reserve that was set aside with what was paid.


```text
        paid  CL reserve  CL reserve + tail  actually due
2015    47.7         0.0                1.4           0.7
2016    54.7         0.9                2.5           2.1
2017    55.7         3.1                4.8           4.3
2018    50.1         5.0                6.6           6.1
2019    51.2        10.0               11.8          11.8
2020    55.6        19.5               21.7          22.3
2021    43.2        27.2               29.3          26.2
2022    32.2        36.2               38.2          36.2
2023    24.2        58.6               61.0          60.3
2024     9.1        69.6               71.9          72.1
total  423.7       230.2              249.3         242.1
```

![Left: share of the ultimate already paid by delay, estimated by chain ladder and programmed. Right: reserve by accident year, with and without a tail factor, compared with the payments actually made later.](figures/ch02-reserve.png)

Three observations. **The chain ladder without a tail underestimates the reserve by 5%** (\$230.2M against \$242.1M actually paid). **With the extrapolated tail, it overestimates it** by 3% (\$249.3M), because the decay estimated on a few noisy delays is slower than the real decay. **With the right tail factor** (the one we can only know here: 1.017), we would get \$241.3M, within 0.3% of reality. The lesson is clear: **on this triangle, the chain ladder estimates the dynamics of the observed delays very well; what makes the difference is what it does not see.**


**A coverage that develops quickly.** The property triangle (claims settled almost entirely within three years) behaves quite differently. The chain ladder without a tail gives \$31.9M against \$32.3M actually paid: a gap of −1.2%. When the tail is negligible, **the method works remarkably well**, and the tail problem disappears. This is why actuaries separate their triangles by **coverage** and never mix slow and fast development.

> ⚠️ **What the chain ladder assumes.** A development pattern that is **stable** over time and independent of the level of the accident year; no change in claims handling, no sudden revision of compensation, no change in the mix of coverages. Each of these assumptions breaks in real life, and each break creates a bias that applies to the *whole* reserve. Section 2.5 gives the tools to diagnose these breaks, estimate the uncertainty, and complete the method with prior information.

> ✅ **Key takeaways.**
> - A reserve is an **estimate of future payments** for claims that have already occurred; it is measured with its uncertainty and judged in hindsight.
> - The **triangle** arranges the payments by accident year and delay; the **diagonals** are calendar years.
> - The **chain ladder** multiplies the last cumulative payment of each year by the mean **development factors** (weighted by volume); recent years carry most of the uncertainty.
> - The **tail** is not in the triangle: it has to be chosen, and it is often the largest source of error.
> - For a coverage that develops quickly, the chain ladder works very well; for a long one, everything is in the tail.

> 📒 **Practice.** Workbook, chapter 2: application 2.6 and exercises 2.7 to 2.8 (chain ladder by hand, development tail, comparison with reality).


## 2.4 ➕ Going further: pricing GLMs and credibility theory

> 🧭 **Optional section.** It opens the hood of the GLM of section 2.2 (deviance, tests, shapes of the continuous variables, regularization), presents **credibility theory**, the actuary's historical tool for balancing *own data* and *prior information*, then compares the GLM with boosting. It assumes Volume II, chapter 2 (GLMs) and Volume III, chapter 2 (boosting).

### 2.4.1 Under the hood of the GLM: deviance and tests

A count GLM describes $E[N_i]=\mu_i=e_i\exp(x_i^\top\beta)$. We fit it by maximizing the likelihood, and we compare models by their **deviance**, which measures the distance to a perfect model (one parameter per observation):
$$D=2\sum_i\Bigl[N_i\ln\frac{N_i}{\hat\mu_i}-(N_i-\hat\mu_i)\Bigr]\qquad(\text{with } 0\ln0=0).$$
It is twice the difference of the log-likelihoods, and it is **the equivalent, for a Poisson model, of the residual sum of squares**. For three contracts with $N=(0,1,0)$ and $\hat\mu=(0.10,\,0.20,\,0.05)$: $D=2\bigl[0.10+(\ln5-0.8)+0.05\bigr]=1.919$.

> 📐 **Likelihood ratio test.** If the model $M_0$ (with $p_0$ parameters) is contained in the model $M_1$ (with $p_1>p_0$), then, under $M_0$, $D_0-D_1\sim\chi^2_{p_1-p_0}$ approximately: adding variables always lowers the deviance, and the test says whether the drop exceeds what chance would give. We use it to decide whether a variable (or a block of levels) deserves its place.

Let us build the model step by step on 2022–2023:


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


```python
from sklearn.linear_model import PoissonRegressor
reg = PoissonRegressor(alpha=1e-4, max_iter=500)              # alpha = strength of the (ridge) penalty
reg.fit(X_cell_tr, y_tr, sample_weight=e_tr)                  # frequency per unit of exposure, weighted by exposure
```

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


![Annual frequency of each pricing cell, raw (gray) and after credibility (blue), by exposure; the orange line is the portfolio mean. The small cells, very scattered, are pulled back toward the mean.](figures/ch02-credibility.png)

The estimation gives a mean of 6.6%, a credibility point of $k\approx503$ years of exposure (much more than the 38 of an individual contract, because the cells gather hundreds of contracts whose *residual* heterogeneity is small) and a median credibility of 33% for a median cell of 242 years of exposure. On 2024, the deviance of the cell frequencies is 277 for the raw experience, 195 for the overall mean and **141 for the credibility estimator**: it beats both, because it follows the data where they are plentiful and is conservative elsewhere.

> 🧪 **Credibility and GLMs.** Both meet the same need with different tools. The **GLM** shares information between cells *through the structure* (one zone relativity and one power relativity hold for all the cells: an additive model on the logarithmic scale); **credibility** shares it *through the mean* (a cell is pulled toward the group). In practice, we combine them: the GLM gives the prior mean of each cell, and credibility doses the gap between the cell's experience and this prior. The theory of random-effects models (Volume II, section 1.7) is its modern form.

### 2.4.5 GLM or boosting?

Volume III showed how often **gradient boosting** wins on tabular data. For pricing, the question is: what is the point of a GLM, which is more rigid? Let us compare them on the frequency, with a Poisson objective, 200 shallow trees (eight leaves), validated out of time:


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


## 2.5 ➕ Going further: chain ladder, Bornhuetter–Ferguson, Mack and bootstrap

> 🧭 **Optional section.** It extends section 2.3: we are now looking not for *a* reserve, but for **a reserve with its uncertainty**; we complete it with prior information, and we examine what makes the chain ladder fail. It assumes section 2.3.

### 2.5.1 The assumptions to check

Mack's chain ladder rests on three assumptions (section 2.3.3), of which the second, a **stable development pattern**, is the most exposed: the factors $f_j$ must be the same for all accident years and all calendar years. In reality, three kinds of events break it:

- a **change in claims handling** (the insurer settles its files faster: all the payments of a diagonal are brought forward);
- a **sudden revaluation** (a court decision or a reform increases the compensation for all the years not yet settled);
- a **change in the portfolio** (a new distribution channel, a new coverage: recent years no longer look like the old ones).

The first two affect **a diagonal** (a calendar year); the third affects **the last rows**. The diagnosis therefore consists in looking, in the residuals, for a structure along a diagonal or a row. We will do so in 2.5.5.

### 2.5.2 Cape Cod and Bornhuetter–Ferguson: adding prior information

The chain ladder has a flaw: it **extrapolates** the last observed cumulative payment of each year. For the last accident year (\$9M paid after a single delay), the reserve is $(\prod_j\hat f_j-1)$ times \$9M: everything rests on a single noisy figure, multiplied by 8.6. If the first payment of the year is exceptionally low or high, so is the reserve, in the same proportion.

The **Bornhuetter–Ferguson** (BF) method replaces this extrapolation with **prior information**: an expected loss ratio $\rho_i$ (from pricing, experience, judgment), applied to the earned premium $P_i$. The expected ultimate is $P_i\rho_i$, and we keep only the **part not yet paid**:
$$\widehat R_i^{\text{BF}}=P_i\,\rho_i\,\bigl(1-\hat p_i\bigr),\qquad \hat p_i=\frac{1}{\prod_{j\ge I-i}\hat f_j},$$
where $\hat p_i$ is the **expected share already paid** at the delay reached by year $i$. The BF reserve does not depend on the payment observed for year $i$: that payment is simply added to the reserve to give the ultimate. The chain ladder, on the other hand, estimates the ultimate by $C_{i,I-i}/\hat p_i$.

> 📐 **BF as a weighted average (credibility).** The BF ultimate is $\hat U^{\text{BF}}_i=C_i+P_i\rho_i(1-\hat p_i)$, and the CL ultimate $\hat U^{\text{CL}}_i=C_i/\hat p_i$. We deduce
> $$\hat U_i^{\text{BF}}=\hat p_i\,\hat U^{\text{CL}}_i+(1-\hat p_i)\,P_i\rho_i.$$
> **The more developed the year ($\hat p_i$ close to 1), the more BF believes the data; the younger the year ($\hat p_i$ close to 0), the more it believes the prior.** This is credibility (section 2.4.4) with the share paid as the weight. The choice of the prior ratio therefore matters mostly for recent years, the ones that carry the reserve.

The **Cape Cod** variant estimates the prior **from the data** instead of fixing it: $\hat\rho=\sum_iC_i\big/\sum_iP_i\hat p_i$ (the mean loss ratio, brought to ultimate), then applies BF.


Let us take a **planning** prior of 80% for both coverages, a value that is reasonable *a priori* but has never been checked against actual results. The ratios actually programmed are, on average, 92% for liability (the inflation of compensation pulls it above the pricing assumption) and 61% for property. Cape Cod finds them: 92% and 61%.

The result, compared with the actual payments:

- **Liability** (actual reserve: \$242.1M): BF with the 80% prior gives \$207.4M (−14%), Cape Cod \$238.3M (−2%). The prior, which is too low, **drags BF down**, especially on recent years: for 2024, BF gives \$60.6M against \$71.9M for the chain ladder (and \$72.1M actually paid).
- **Property** (actual reserve: \$32.3M): BF with 80% gives \$41.6M (+29%), because the prior is **too high** here; Cape Cod, which learns the ratio from the data, gives \$32.0M (−1.0%).

**So BF is not "better" than the chain ladder: it is better when the prior is good and the data are noisy, worse when the prior is wrong.** Its advantage is that it is **stable**: a drift in the first payment does not carry the reserve away with it. Cape Cod keeps this stability while getting rid of the risk of a badly chosen prior, at the cost of an assumption (the same ratio for all years, which is not strictly true here because of inflation).

### 2.5.3 Mack's prediction error

A reserve is the **mean** of a distribution; its uncertainty is what the **mean squared error of prediction** (MSEP) measures, and the square root of the MSEP is the standard error of the reserve. Under his assumptions, Mack (1993) obtained an explicit formula for the MSEP of the ultimate of an accident year $i$ that has reached delay $d_i$:
$$\widehat{\mathrm{MSEP}}(\hat U_i)=\hat U_i^{\,2}\sum_{k=d_i}^{J-1}\frac{\hat\sigma_k^2}{\hat f_k^{\,2}}\Bigl(\frac{1}{\hat C_{i,k}}+\frac{1}{\sum_{j}C_{j,k}}\Bigr),$$
$$\hat\sigma_k^2=\frac{1}{n_k-1}\sum_jC_{j,k}\Bigl(\frac{C_{j,k+1}}{C_{j,k}}-\hat f_k\Bigr)^2,$$
where $n_k$ is the number of years available at delay $k$ and the sums over $j$ run over the years used to estimate $\hat f_k$. Two terms, two sources of uncertainty: $1/\hat C_{i,k}$ is the **process variance** (the pure chance of the future payments, stronger when the amount is small) and $1/\sum_jC_{j,k}$ the **estimation variance** (the factors are estimated with limited precision). For the **total** of all years, we must add the covariances between years, which exist because **the same estimated factors** are used for all the rows.


```text
       reserve  standard error  coefficient of variation
2017     3.063           0.203                     0.066
2018     5.022           0.372                     0.074
2019    10.042           0.587                     0.058
2020    19.522           0.824                     0.042
2021    27.200           0.972                     0.036
2022    36.233           1.256                     0.035
2023    58.579           2.103                     0.036
2024    69.589           3.554                     0.051
total  230.159           5.359                     0.023
```

(Amounts in millions of dollars. The years 2015 and 2016, whose reserve is almost zero, are left out of the table.) For liability, the standard error of the total reserve is **\$5.4M**, or 2.3% of the reserve: a reassuring figure. By year, the coefficient of variation goes from 3% to 7% (years 2017 to 2024); the last year alone has a standard error of \$3.6M. For the coverage that develops quickly, the standard error is \$1.3M for a reserve of \$31.9M (4%).

Now for the comparison with reality, which gives this figure its proper meaning: the actual reserve exceeds that of the chain ladder without a tail by **2.2 Mack standard errors**. In other words, **the error actually made is well beyond what the stated standard error suggests**, because Mack's formula covers only the randomness of the payments and the estimation of the factors **under the assumption that the observed pattern continues**: it covers neither the tail nor breaks in the pattern. With the extrapolated tail, the gap falls to 1.3 standard errors.

> ⚠️ **Mack's error is a floor.** It measures the *statistical uncertainty conditional on the model*. The **model** uncertainty (tail, break in the pattern, choice of method) is generally much larger. Risk departments take it into account by widening these intervals or by comparing several methods (section 2.5.6).

### 2.5.4 The "overdispersed Poisson" bootstrap

Mack gives a standard deviation, not a distribution. To obtain **all the quantiles** (the 75th percentile for a prudent reserve, the 99.5th for the regulation, chapter 4), we simulate. The **England and Verrall bootstrap** rests on the fact that the chain ladder is exactly the estimation of an overdispersed Poisson (ODP) model for the **incremental** payments: $E[Y_{ij}]=\exp(a_i+b_j)=\mu_{ij}$, $\mathrm{Var}(Y_{ij})=\phi\,\mu_{ij}$. The Poisson GLM with a row effect and a column effect gives the same reserve as the chain ladder.

The algorithm has five steps: (1) fit the GLM on the observed triangle and get the $\hat\mu_{ij}$; (2) compute the **Pearson residuals** $r_{ij}=(y_{ij}-\hat\mu_{ij})/\sqrt{\hat\mu_{ij}}$, corrected for the number of parameters; (3) **resample** these residuals with replacement and deduce a pseudo-observed triangle $y^*_{ij}=\hat\mu_{ij}+r^*_{ij}\sqrt{\hat\mu_{ij}}$; (4) **refit** the model on $y^*$ (estimation uncertainty); (5) **simulate** the future payments from an overdispersed Poisson distribution with mean $\hat\mu^*_{ij}$ (process uncertainty), and add them up. We repeat 1,000 times.


![Distribution of the total liability reserve obtained with the overdispersed Poisson bootstrap (1,000 simulations); black line: chain ladder reserve; red line: 99.5% quantile; dashed orange line: reserve actually paid later.](figures/ch02-bootstrap.png)

The central reserve of the ODP model is \$230.2M, **identical to that of the chain ladder** (a gap of 0.000%), which confirms the equivalence announced above. The standard deviation of the simulated distribution is \$5.6M (against \$5.4M for Mack: the two methods measure the same thing and agree). The estimated dispersion is $\hat\phi\approx17{,}906$ dollars (the program had set it at \$20,000). The quantiles are: median \$230.4M, 75th percentile \$234.1M, 95th \$239.4M, 99.5th \$245.3M. The **reserve actually paid** (\$242.1M) sits at the 98th percentile of this distribution: it is within the range, but far from the center, which is consistent with what we know (the tail is not in the triangle).


> 🧪 **What are the quantiles of a reserve for?** Three things: (1) setting a **prudent** reserve (at the 75th percentile, for example); (2) measuring the **reserving risk** that Solvency II requires insurers to cover with capital (the difference between the 99.5th percentile and the mean, chapter 4, section 4.2); (3) comparing coverages or methods. A well-made bootstrap on a ten-year triangle remains a **rough** tool: a single pattern of residuals, years assumed independent, a fixed tail.

### 2.5.5 When the calendar assumption fails: the "shock" triangle

The third triangle was made with a **shock of +12%** on all the payments of calendar year 2022 (an entire diagonal), on top of the usual inflation. This is exactly the type of event that violates Mack's assumption. How can we detect it?

**Residuals by calendar year.** We fit the ODP model, compute the Pearson residuals of each cell, and arrange them **by diagonal**. If the pattern is stable, the residuals of a diagonal have no reason to share the same sign.


![Pearson residuals of the ODP model, cell by cell, for the stable triangle (left) and for the triangle with a calendar shock (right); red: payment above the model, blue: below. The shock diagonal (calendar year 2022, marked with black dots) appears as a reddish band.](figures/ch02-residuals.png)

On the stable triangle, the mean residual of a diagonal does not exceed 0.73 in absolute value; on the "shock" triangle, the 2022 diagonal has a mean residual of **1.41**, and no other exceeds 0.60. **The shock can be seen in one picture, well before it shows in the reserve.** Second symptom: Mack's error for the total goes from \$5.4M (stable triangle) to \$8.2M (shock triangle): the model perceives a disorder in the factors without locating it.

**And the reserve?** Without a tail, the chain ladder gives \$242.2M against \$243.5M actually paid: almost right. This is a **compensation** effect: the 2022 shock inflated the factors and the cumulative payments, which pushes the reserve up, while the missing tail pulls it down; the two effects almost cancel out. The proof that the method is not what is good here: as soon as we add the extrapolated tail, which amplifies the inflated factors, the reserve rises to \$262.6M, 8% too much (against 3% on the stable triangle). And, year by year, the gaps reach 26%. A compensation of this kind is **luck**, not a property of the method.

To see the damage when the luck runs out, let us move the shock to **the last diagonal** of the stable triangle (the payments of the current year are increased by 12%, and nothing happens afterwards):


The chain ladder reserve goes to \$280.0M, 16% **more** than the reserve actually paid: the model took a calendar accident for a trend and spread it over the whole reserve. Corrected for the shock (if we know about it and deflate the diagonal), it comes back to \$249.3M (a gap of 3%). **What is at stake is not the method but knowledge of the portfolio**: knowing that a diagonal is abnormal is worth more than any amount of sophistication. The remedies all belong to the same family: excluding or deflating the doubtful diagonal in the factors, adding a **calendar effect** to the GLM (and accepting that it must be extended), or changing method (BF, which is less sensitive because it relies less on the last cumulative payment).

### 2.5.6 Comparing the methods with the actual payments

Let us sum up what each method gives, for the three triangles, with the gap to the reserve actually paid (in %):


```text
                                     liability     property         shock
method ($ million)                                                       
CL without tail                    230.2 (-5%)   31.9 (-1%)   242.2 (-1%)
CL with tail                       249.3 (+3%)   31.9 (-1%)   262.6 (+8%)
Bornhuetter-Ferguson              207.4 (-14%)  41.6 (+29%)  212.2 (-13%)
Cape Cod                           238.3 (-2%)   32.0 (-1%)   249.3 (+2%)
ODP bootstrap median (liability)   230.4 (-5%)                           
reserve actually paid                    242.1         32.3         243.5
```

Three lessons. **Cape Cod is the most consistent here** (gaps of −2%, −1% and +2%): its assumption (the same loss ratio for all years) is almost true in these data, and although it uses the same extrapolated tail as the chain ladder, it does not simply multiply the last cumulative payment of each year; in a portfolio whose ratio changes from one year to the next, it would lose this advantage. **The chain ladder** is excellent when the tail is short (property: −1%) and depends entirely on the tail when it is not: from −5% without a tail to +3% with the extrapolated tail for liability, and +8% on the shock triangle. **BF with a wrong prior is the worst of the methods** (−14%, +29% and −13%): it is stable, but it is stable around the wrong figure.

The practical conclusion is not "use Cape Cod": it is that **the largest gaps come from the assumptions (tail, prior, stability of the calendar), not from the estimators**. Hence the discipline: apply **several methods**, explain their differences, look at the residuals, then set the reserve with documented judgment. This is what actuaries call a *best estimate*, and it is also what Solvency II asks for (chapter 4, section 4.2).

> ✅ **Key takeaways.**
> - **BF** replaces the extrapolation of the last cumulative payment with a prior; it is an average of the chain ladder and the prior, weighted by the share paid. A wrong prior gives a wrong reserve; **Cape Cod** learns the prior from the data.
> - **Mack's** formula gives the prediction error of the chain ladder (process + estimation); it is a **floor**: it ignores the tail and breaks in the pattern.
> - The **ODP bootstrap** gives back the chain ladder reserve and its full **distribution**; its quantiles serve prudence and capital.
> - A **calendar shock** (diagonal) shows up in the residuals by diagonal; it can cancel out in the total and be paid for elsewhere. Knowledge of the portfolio comes before the method.
> - Good practice is to compare several methods and explain their differences, not to choose a single one.

> 📒 **Practice.** Workbook, chapter 2: application 2.8 and exercises 2.11 to 2.13 (Bornhuetter–Ferguson, Mack's error, bootstrap, diagnosis of a calendar shock).


## 2.6 ➕ Going further: health insurance

> 🧭 **Optional section.** Health insurance reuses the pricing toolbox (GLM, Gamma/Tweedie, out-of-time validation), but it raises problems of another kind: the cost is **continuous and almost always positive** (we all use some health care), it is **concentrated** on a minority of sick people, and **the choice of the coverage level depends on the health of the member**. The data are those of `health_members.csv` (simulated).

### 2.6.1 What does health care cost?

The file has 39,112 *member-year* rows (2022 to 2024) for 15,884 different people, that is 35,792 years of exposure. The mean annual cost is \$1,412 per year of exposure. It is made up of four items.


```text
consultations    22%
hospital         59%
pharmacy         11%
dental            8%
```

**Hospital care** accounts for 59% of the cost, consultations 22%, pharmacy 11%, dental care 8%. Above all, the cost is **highly concentrated**: the costliest 5% of member-years represent 46% of the total cost, the costliest 10% represent 62%, and the costliest 1% alone 17%. This concentration is less extreme than that of auto claims (section 2.1.5), but it dominates risk management: **the cost of a health portfolio is decided by a few sick people**.

![Left: concentration curve of the cost (the further it is from the diagonal, the more the cost is concentrated on few members). Right: annual cost per year of exposure by age band, with and without a chronic condition; the points with a chronic condition at the extreme ages rest on few members.](figures/ch02-health.png)

Two factors dominate. **Age**: from \$904 for ages 18 to 29 to \$2,280 for ages 75 and over. And a **chronic condition** (a long-term illness): it affects 17% of the rows and multiplies the cost by about 3.5. Unlike in auto insurance, **the share of members without any cost is almost zero** (0.003% of the rows): everyone uses at least some pharmacy products. "Zero-inflated" or "two-part" models (the probability of having a cost, then the amount) are therefore of no use here.

### 2.6.2 Modeling the annual cost

Since the cost per year of exposure is positive and asymmetric, we model it with a **Gamma GLM with a log link**, weighted by the exposure (a row covering three months weighs a quarter of a one-year row). We compare four tariffs, from the simplest to the finest, on 2022–2023 for estimation and on 2024 for judgment:

```python
tr_h = health[health["year"] <= 2023]
model = smf.glm("cpe ~ age + I(age ** 2) + chronic + C(level) + C(sex)", tr_h,
                family=sm.families.Gamma(sm.families.links.Log()), freq_weights=tr_h["exposure"]).fit()
```


```text
                             2024 Gini  predicted / observed
tariff                                                      
flat                            -0.002                 0.974
age                              0.143                 0.997
age + chronic                    0.304                 0.998
age + chronic + level + sex      0.321                 0.999
```

The Gini index goes from about 0 for the flat tariff to 0.14 with age alone, 0.30 when we add the chronic condition and 0.32 with the coverage level and sex (noise of a random tariff: 0.011). The **chronic condition** brings the largest gain: it is information that the insurer knows (from declarations and past reimbursements) and that separates the costs sharply. The coverage level still adds something, but for a reason that is not at all the one people think of: this is the subject of the next section. The full tariff is calibrated at 100% of the cost observed in 2024 (predicted over observed).

### 2.6.3 Adverse selection and moral hazard

Let us look at the cost by coverage level (basic, comfort, premium):


```text
         cost per year of exposure  chronic share (%)  mean age
level                                                          
basic                       1052.0                9.5      44.4
comfort                     1423.0               17.3      45.0
premium                     2246.0               35.9      46.2
```

The "premium" level costs 2.1 times as much as the "basic" level (1.35 times for "comfort"). It would be wrong to see this as the consequence of better coverage alone. Two very different mechanisms are mixed together here:

- **adverse selection**: sick people choose the best coverage more often (the share of members with a chronic condition goes from 10% in basic to 36% in premium); the mean age, on the other hand, is almost the same (44.4 and 46.2 years);
- **moral hazard**: more generous coverage **changes behavior** (people see the doctor more often, they use dental care).

To separate them, we fit a model on age, the chronic condition and sex: the adjusted "level" effect is then **1.48** for premium (95% interval from 1.38 to 1.59) and 1.18 for comfort. The decomposition is multiplicative: the ratio of 2.20 (close to the raw ratio, but computed with the fitted values of the model) equals 1.48 of **selection** (what they would cost with the "basic" behavior, relative to the cost of the basic members) times 1.48 of **moral hazard**. The two effects carry equal weight.

> ⚠️ **Why this is a pricing problem.** If we price the difference between levels on the raw ratio (2.1), we charge the member for a difference in behavior that is in reality, for half of it, a difference in health: the price of the premium level becomes prohibitive for those who have no chronic condition, who then leave that level, which raises the mean cost of those who remain even further. This is the classic **adverse selection spiral**. The insurer must price the level on the **actual composition** of its members (and monitor it), and protect itself with waiting periods, medical underwriting or an openly accepted **pooling** of risks.

### 2.6.4 Morbidity table and risk pooling

A **morbidity table** gives, by age, the frequency and the mean cost of health events. Here we read it by age band: the number of hospital stays per 1,000 years of exposure, the mean cost of a stay, the annual number of consultations and the annual cost.


```text
       stays / 1000 years  mean cost of a stay ($)  consultations / year  annual cost ($)  exposure (years)
band                                                                                                       
0-17                 84.0                   5775.4                   4.1            852.9            1036.3
18-29                98.7                   4692.9                   5.2            904.5            6098.4
30-44               142.3                   4944.1                   6.5           1227.7           12162.4
45-59               195.3                   5080.9                   8.2           1617.9            9356.8
60-74               218.7                   5010.1                   9.8           1805.7            4659.3
75+                 278.4                   5100.5                  11.8           2280.5            2478.7
```

Three regularities. Hospital stays increase with age: from 84 per 1,000 years of exposure for ages 0 to 17 to 278 for ages 75 and over. So do consultations (from 4.1 to 11.8 per year). By contrast, **the mean cost of a stay varies little and without a clear trend** (\$4,693 to \$5,775 depending on the age band): it is the *frequency*, not the severity, that increases with age. We find again the frequency × severity decomposition of section 2.2.

**Pool the risk, or price by age?** A mutual insurer can apply a **single premium** (pooling) or a premium by age. With a single premium equal to the mean cost (\$1,412), members under 30 (who represent 20% of the exposure) pay 57% **more** than their cost (\$897 per year), and subsidize the others. This is a choice of solidarity, and it has a price: if 30% of the under-30s leave (because a competitor offers them a lower price), the break-even premium of those who remain rises to \$1,445, or **2.3% more**, which encourages other good risks to leave in turn. Solidarity is sustainable only if it is **regulated** (compulsory insurance, pricing rules common to the whole market) or compensated (risk adjustment between insurers).

### 2.6.5 Medical inflation, large risks and risk adjustment

**Trend.** Health costs grow with prices, but also with how often people use care. A model that controls for age, chronic condition, level and sex, and adds the year, estimates the annual trend of the cost per unit of exposure.


The estimate is 2.0% per year (95% interval from −1.0% to 5.2%). The programmed truth is an inflation of 3% on the unit cost of consultations and hospital stays, and zero on the other items: the overall result therefore naturally sits a little below 3%. **A trend must be projected to the year being priced**: without an adjustment, a tariff built on past years is late from the start.

**Large risks.** The 899 rows with an annual cost above \$10,000 are only 2.3% of the rows, but 30% of the cost. As in auto insurance (section 2.1.5), we treat them separately: we **cap** the individual cost in the tariff and share the cost beyond the cap (a **pooling of large risks** between insurers, or reinsurance: chapter 6).

**Risk adjustment.** When several insurers share the same compulsory market with a common premium, the one that attracts the sick is penalized. This is corrected by a **risk adjustment**: each insurer pays or receives a compensation that depends on the profile of its members (age, sex, chronic condition), computed from a cost model like that of section 2.6.2. It is the most direct application of what we have done, with a political stake: what is compensated (age, chronic condition) and what is not (behavior) is decided by law.

> ✅ **Key takeaways.**
> - Health cost is **almost always positive** (a Gamma GLM is suitable, no zero-inflated model needed) and **highly concentrated** on a few members.
> - The dominant factors are **age** and a **chronic condition**; the cost of a stay varies little with age, it is the **frequency** that grows.
> - The raw effect of the coverage level mixes **adverse selection** and **moral hazard**; an adjusted model lets us separate them (here, in equal parts).
> - A **single** premium subsidizes older members at the expense of the young; if the young leave, the break-even premium of those who remain rises (adverse selection spiral): solidarity needs a framework.
> - Large risks are capped and pooled; **risk adjustment** compensates for differences in profile between insurers.

> 📒 **Practice.** Workbook, chapter 2: application 2.9 and exercise 2.14 (health cost, adverse selection and moral hazard, morbidity table).


## Chapter 2 summary

You can now:

- **decompose** the cost of a contract into a frequency and a severity, estimate a frequency **on the exposure** (and not on the number of contracts), recognize **overdispersion** and model it with a negative binomial (Poisson–Gamma);
- **describe** asymmetric amounts (Gamma for the body, generalized Pareto for the tail), measure the weight of large claims, **cap** them and pool their cost, and rebuild the **annual claims cost** of a portfolio with the collective risk model;
- **build a tariff**: pure premium $=E[N\mid x]\,E[X\mid x]$ with two GLMs (or one Tweedie), loadings $(\pi+F)/(1-\tau-m)$, readable relativities, then **validate it out of time** (ordered Lorenz curve, Gini and its interval, reading by tenths) and measure the price of a tariff that is too coarse (**adverse selection**);
- **set reserves** with a triangle and the *chain ladder*, choose a **tail**, and **judge** a reserve **in hindsight** against the actual payments;
- (optional) read the **deviance** and the tests of a GLM, choose the shape of the variables, **regularize**, balance experience and prior with Bühlmann–Straub **credibility**, compare a GLM with boosting;
- (optional) estimate a reserve **with its uncertainty** (Bornhuetter–Ferguson, Cape Cod, Mack, ODP bootstrap), diagnose a **calendar shock** with the residuals by diagonal;
- (optional) analyze a **health** portfolio: concentration of costs, adverse selection and moral hazard, morbidity table, risk pooling.

The following table sums up **what we measured**, with the programmed truth when we know it:

| Question | Measured result | Truth or reference |
|---|---|---|
| Annual frequency (auto) | 6.61% | about 6.5% |
| Heterogeneity $\alpha$ (negative binomial) | 0.47 ± 0.09 | 0.4 |
| Share of the cost due to claims > \$100,000 | 53% for 1.6% of the claims | programmed Pareto tail |
| 99.5% quantile of the annual claims cost | \$23.9M (mean \$17.1M) | plausible floor |
| Gini of the full tariff, 2024 | 0.18 (flat: 0.02) | noise of a random tariff: ± 0.04 |
| Loss ratio of a flat tariff after adverse selection | 114% | 97% before |
| Liability reserve by chain ladder, without tail | \$230.2M | actual: \$242.1M |
| Liability reserve by chain ladder, with extrapolated tail | \$249.3M | actual: \$242.1M |
| Mack's error on the total reserve (liability) | \$5.4M | the actual error is much larger |
| Property reserve (quick development) | \$31.9M | actual: \$32.3M |
| "Premium" level against "basic" (health) | raw ×2.1, adjusted ×1.48 | selection and moral hazard in equal parts |

Three ideas reach beyond this chapter. **First, the quality of an insurance model is decided in the tails and the assumptions**, not in the likelihood: the annual claims cost depends on a few claims, the reserve on the tail of the triangle. **Second, a risk figure always comes with its uncertainty and an out-of-time validation**: a Gini without an interval, a reserve without a prediction error, a 99.5% quantile without a word about its fragility are not results. **Finally, a tariff and a reserve are decisions**: they commit money, create subsidies between policyholders, expose the insurer to adverse selection, and their "right" value is known only years later.

> 📒 **Practice.** Workbook, chapter 2: applications 2.1 to 2.9 (counting and exposure, negative binomial, Pareto tail, collective risk model, frequency and severity GLMs, validation and adverse selection, chain ladder, Bornhuetter–Ferguson/Mack/bootstrap, health) and exercises 2.1 to 2.14.

Chapter 3 takes up the **annual claims cost** and its tails from another angle: that of **risk measures** (value at risk, expected loss beyond the threshold) and **stress tests**, which serve a bank just as well as a mutual insurer.
