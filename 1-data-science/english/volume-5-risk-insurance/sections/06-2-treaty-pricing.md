## 6.2 Pricing a treaty

How much should the layer "\$1M xs \$1M" cost? The reinsurer answers with a **pure premium** (the expected annual loss of the layer), then with a **loading** for risk and expenses. This section estimates the pure premium in three ways (experience, tail distribution, exposure), compares them with the **programmed truth**, measures the uncertainty of each one, deals separately with catastrophes, and finally goes from the pure premium to the technical premium.

### 6.2.1 Experience: the burning cost and the exposure trap

The most natural method asks: "**how much would the layer have cost in each past year?**". We replay the claims history through the layer, year by year, and take the average. This is the **burning cost** (what the layer has "burned" in the past).

For this average to mean something, each past year must be brought **to the situation of the year covered**. Three corrections are needed:

1. **Develop** the recent claims, whose final amount is not known yet (chapter 2, sections 2.3 and 2.5). In our data, the amounts are final; in practice, this is a step in its own right.
2. **Index** past amounts to the current cost level (claims inflation), **before** applying the layer, since the layer applies to each claim at today's prices.
3. **Adjust for exposure**: a year when the portfolio was smaller would have produced more claims with today's portfolio.

With $C_t$ the loss of the layer in year $t$ and $E_t$ the exposure of that year (number of risks, premiums, sums insured…), the burning cost for the covered year $T$ is
$$\mathrm{BC}=\frac1n\sum_{t=1}^{n}C_t\cdot\frac{E_T}{E_t}.$$

Here the portfolio grows by 3% a year: the 2025 exposure is $1.03^{15}\approx1.56$ times that of 2010. Let us compare the **raw** burning cost (no correction) with the one **adjusted** for exposure, on the following three "per risk" layers.

```python
for a, L in T.LAYERS:
    raw, _ = T.burning_cost(claims, a, L, adjust=False)
    adjusted, _ = T.burning_cost(claims, a, L)
    print(f"{L/1e6:g} xs {a/1e6:g}: raw ${raw/1e6:.2f}M  adjusted ${adjusted/1e6:.2f}M  truth ${T.true_price(a, L)/1e6:.2f}M")
```
<!--output-->
```text
0.5 xs 0.5: raw $3.19M  adjusted $4.07M  truth $4.47M
1 xs 1: raw $1.95M  adjusted $2.50M  truth $2.63M
2 xs 2: raw $0.78M  adjusted $1.01M  truth $1.42M
```

The raw burning cost underestimates the three layers by 29, 26 and 45%: it treats 2010 and 2024 as if the portfolio had always been the same size. Adjusting for exposure removes this **bias** (what remains are gaps of -9%, -5% and -29%, signs included, which come from the **sampling noise** that we will measure in 6.2.4).

![Annual loss of each layer, raw (gray) and brought to the 2025 exposure (blue). The orange line is the true expected annual loss.](figures/ch06-burning.png)

The figure shows what the average hides: the high layer ("\$2M xs \$2M") cost **less than \$0.09 million a year from 2015 to 2021**, then up to \$2.1 million in 2024. A price based on the quiet period alone would have been absurdly low.

> ⚠️ **Indexing is an assumption, not a formality.** Claims inflation is **applied before the layer**, and the layer **amplifies it**: if all claims grow by 4% a year, a claim of \$900,000 becomes about \$1.33 million in ten years, which means that it **enters** the layer "\$1M xs \$1M" that it did not touch before. This is the **leverage effect of inflation on layers**. In our data there is **no** severity inflation: on the claims above \$500,000, the slope of the logarithm of the amount against the year is -0.41% a year (statistically zero). Had we indexed at 4% out of habit, the three layers would have been overestimated by 46, 73 and 86%: an error of **+86%** on the highest layer. The indexation rate must be **estimated and justified**, not inherited.

```python hide
raw_ = np.array([T.burning_cost(claims, a, L, adjust=False)[0] for a, L in T.LAYERS])
adj_ = np.array([T.burning_cost(claims, a, L)[0] for a, L in T.LAYERS])
true_ = np.array([T.true_price(a, L) for a, L in T.LAYERS])
for i in range(3):
    NUM(f"bc_raw{i+1}", raw_[i]); NUM(f"bc_adj{i+1}", adj_[i]); NUM(f"true{i+1}", true_[i])
    NUM(f"err_raw{i+1}", 1 - raw_[i] / true_[i]); NUM(f"err_adj{i+1}", adj_[i] / true_[i] - 1)
assert (raw_ < true_).all()
NUM("growth15", 1.03 ** 15)
adj_per_year = T.burning_cost(claims, 2e6, 2e6)[1] * T.factor_2025(T.YEARS)
quiet = adj_per_year[(T.YEARS >= 2015) & (T.YEARS <= 2021)].max()
NUM("quiet_max", quiet); NUM("peak24", adj_per_year[-1])
assert quiet < 1.5e5 and adj_per_year[-1] > 1.5e6
large = claims[claims["amount"] > 5e5]
slope = np.polyfit(large["accident_year"], np.log(large["amount"]), 1)[0]
res_slope = stats.linregress(large["accident_year"], np.log(large["amount"]))
assert res_slope.pvalue > 0.1
NUM("slope", slope)
# mistaken indexation at 4% a year
infl = []
for a, L in T.LAYERS:
    per_year = np.array([T.layer(claims.loc[claims["accident_year"] == y, "amount"].values * 1.04 ** (2025 - y), a, L).sum() for y in T.YEARS])
    infl.append((per_year * T.factor_2025(T.YEARS)).mean())
infl = np.array(infl)
assert (infl > true_).all()
for i in range(3):
    NUM(f"err_inf{i+1}", infl[i] / true_[i] - 1)
T.fig_burning(claims)
```
<!--output-->
```text
NUM bc_raw1 3188263.0
NUM bc_adj1 4073586.695252367
NUM true1 4465085.120343618
NUM err_raw1 0.285956949516196
NUM err_adj1 -0.0876799466392083
NUM bc_raw2 1951204.4666666666
NUM bc_adj2 2498983.149580004
NUM true2 2628092.0358020714
NUM err_raw2 0.25755854814606005
NUM err_adj2 -0.04912647063468012
NUM bc_raw3 777889.0666666667
NUM bc_adj3 1008346.2640672157
NUM true3 1422932.271331718
NUM err_raw3 0.45331968194196437
NUM err_adj3 -0.29136032376052057
NUM growth15 1.557967416600765
NUM quiet_max 86832.02199879555
NUM peak24 2060000.0
NUM slope -0.004071893990564025
NUM err_inf1 0.4633824292588222
NUM err_inf2 0.7323388703859011
NUM err_inf3 0.8647520160326458
figure: ch06-burning.png
```

> 📒 **Practice.** Workbook, chapter 6: application 6.3 and exercises 6.6 and 6.7.

### 6.2.2 Exposure rating

The burning cost needs a history. For a **new treaty**, or a layer that has never been hit, we cannot rely on it. **Exposure rating** starts from another idea: instead of observing what the layer has cost, we **describe how claims are distributed** with an **exposure curve**, and deduce from it the share of the total loss that falls in the layer.

Let $X$ be a claim. The **exposure curve** (or normalized *limited expected value*) is
$$G(d)=\frac{E[\min(X,d)]}{E[X]},$$
the **share of the expected loss that lies below the cap $d$**. The expected loss of a layer "$L$ xs $a$" is then
$$E\bigl[\min(\max(X-a,0),L)\bigr]=E[X]\,\bigl(G(a+L)-G(a)\bigr),$$
since $\min(\max(X-a,0),L)=\min(X,a+L)-\min(X,a)$. Multiplied by the expected number of claims $\lambda$, it gives the pure premium of the layer. In practice, the curve is applied to **each risk with sum insured $V_i$** (the relative cap is $d/V_i$), using curves published for each type of risk: this is what is done for industrial risks, when the history is thin.

Our dataset has no sums insured; we can still **estimate the exposure curve from the claims themselves**, in dollars.

| Cap $d$ (\$) | 100,000 | 250,000 | 500,000 | 1,000,000 | 2,000,000 | 3,000,000 |
|---|---:|---:|---:|---:|---:|---:|
| $G(d)$ | 37.8% | 56.9% | 73.5% | 87.7% | 96.4% | 99.3% |

How to read it: 73.5% of the expected loss lies below \$500,000 per claim; the **remaining 26.5%** come from the parts of claims above \$500,000, and 12.3% from those above \$1 million. In millions of dollars, the layer "1 xs 1" therefore receives $G(2)-G(1)=8.7\%$ of the loss: multiplying by the expected annual loss (249 claims with a mean of \$115,984), we find \$2.52 million, against a true value of \$2.63 million. For the three layers, this "**frequency × empirical severity**" approach gives \$4.11, \$2.52 and \$1.00 million.

#### An example by hand with a Pareto distribution

Suppose that there are 15 claims a year above \$500,000 and that they follow a Pareto distribution with parameter 2: $P(X>x\mid X>u)=(u/x)^2$ with $u=500{,}000$. The expected annual loss of the layer "\$1M xs \$1M", in dollars, is
$$15\int_{1{,}000{,}000}^{2{,}000{,}000}\Bigl(\frac{500{,}000}{x}\Bigr)^2dx=15\times(500{,}000)^2\Bigl(\frac1{1{,}000{,}000}-\frac1{2{,}000{,}000}\Bigr)=15\times125{,}000=1{,}875{,}000.$$
We can see the mechanism: **everything rests on the assumed shape of the tail**. With an exponent of 1.5 (heavier tail), the same layer would cost \$3.11 million; with 3 (lighter tail), \$0.70 million.

```python hide
xs_ = claims["amount"].values
G = lambda d: T.empirical_lev(xs_, d) / xs_.mean()
for i, d in enumerate([1e5, 2.5e5, 5e5, 1e6, 2e6, 3e6]):
    NUM(f"g{i+1}", G(d))
NUM("above500", 1 - G(5e5)); NUM("above1m", 1 - G(1e6)); NUM("share2", G(2e6) - G(1e6))
fs = np.array([T.LAMBDA_2025 * (T.empirical_lev(xs_, a + L) - T.empirical_lev(xs_, a)) for a, L in T.LAYERS])
for i in range(3):
    NUM(f"fs{i+1}", fs[i])
def pareto_layer(lam_u, u, alpha, a, L):
    return lam_u * u ** alpha / (1 - alpha) * ((a + L) ** (1 - alpha) - a ** (1 - alpha))
from scipy import integrate
assert abs(pareto_layer(15, 5e5, 2, 1e6, 1e6) - 1.875e6) < 1e-3
assert abs(integrate.quad(lambda t: 15 * (5e5 / t) ** 2, 1e6, 2e6)[0] - 1.875e6) < 1
NUM("pareto15", pareto_layer(15, 5e5, 1.5, 1e6, 1e6)); NUM("pareto3", pareto_layer(15, 5e5, 3, 1e6, 1e6))
```
<!--output-->
```text
NUM g1 0.3780583875877824
NUM g2 0.5688159003728724
NUM g3 0.7350040159071133
NUM g4 0.8772860224648623
NUM g5 0.9643620531191013
NUM g6 0.992672310553852
NUM above500 0.2649959840928867
NUM above1m 0.12271397753513769
NUM share2 0.08707603065423897
NUM fs1 4113631.361949319
NUM fs2 2517526.2792484816
NUM fs3 1003665.2750282793
NUM pareto15 3106601.717798213
NUM pareto3 703125.0
```

> 💡 **Two methods, two kinds of information.** The burning cost says what the layer **has cost**; exposure rating says what the layer **should cost** if claims are distributed as the curve assumes. When the history is rich, the first is more honest; when it is thin, the second is the only one available, and its validity depends on the curve you choose.

### 6.2.3 Fitting a tail distribution: the GPD

The burning cost of the high layer rests on very few claims. To make better use of the information, we **fit a distribution** to the tail and calculate the premium with a formula. Extreme value theory (Volume II, section 6.5) guarantees that, under general conditions, the excesses over a high threshold $u$ follow a **generalized Pareto distribution** (GPD):
$$P(X-u>y\mid X>u)=\Bigl(1+\xi\,\frac{y}{\beta}\Bigr)^{-1/\xi},\qquad y\ge0,$$
where $\xi$ is the **tail index** (the larger it is, the heavier the tail; $\xi\ge1$ makes the mean infinite) and $\beta$ a scale parameter.

For a threshold $u$ and an annual number $\lambda_u$ of claims above it, the pure premium of a layer "$L$ xs $a$" with $a\ge u$ is
$$\lambda_u\int_a^{a+L}\Bigl(1+\xi\,\frac{x-u}{\beta}\Bigr)^{-1/\xi}dx=\lambda_u\,\frac{\beta}{1-\xi}\Bigl[\Bigl(1+\xi\frac{a-u}{\beta}\Bigr)^{1-1/\xi}-\Bigl(1+\xi\frac{a+L-u}{\beta}\Bigr)^{1-1/\xi}\Bigr].$$

> 📐 **Where this formula comes from.** For a claim $X$, $\min(\max(X-a,0),L)=\int_a^{a+L}\mathbf 1\{X>x\}\,dx$. Taking the expected value (swapping integral and expectation, Fubini's theorem) and multiplying by the annual number $\lambda$ of claims, the expected annual loss is $\int_a^{a+L}\lambda P(X>x)\,dx$. Now, for $x\ge u$, $\lambda P(X>x)=\lambda_u\,P(X>x\mid X>u)$, the survival function of the GPD. An antiderivative of $\bigl(1+\xi\frac{x-u}{\beta}\bigr)^{-1/\xi}$ is $-\frac{\beta}{1-\xi}\bigl(1+\xi\frac{x-u}{\beta}\bigr)^{1-1/\xi}$, hence the formula.

Let us fit it at the threshold of \$500,000, with the annual number of claims above the threshold brought to the 2025 exposure.

```python
u = 5e5
excesses = claims["amount"].values[claims["amount"].values > u] - u
xi, _, beta = stats.genpareto.fit(excesses, floc=0)
lam_u = T.exceedance_rate(claims, u)
print(f"n = {len(excesses)}  xi = {xi:.3f}  beta = {beta:,.0f}  lambda_u = {lam_u:.1f} per year")
```
<!--output-->
```text
n = 177  xi = 0.416  beta = 312,975  lambda_u = 15.0 per year
```

We get $\hat\xi=0.416$ and $\hat\beta=312{,}975$ dollars on 177 excesses, that is, 15.0 a year at the 2025 level. The prices given by the formula are \$4.11, \$2.21 and \$1.02 million for the three layers.

> ⚠️ **Choosing the threshold is choosing a model.** If $u$ is too low, the distribution no longer follows the GPD (the body of the distribution gets mixed in); if it is too high, too few points are left. We look at the **stability** of $\hat\xi$ as $u$ varies. The figure below shows it: $\hat\xi$ is 0.22 at the threshold of \$300,000, 0.42 at \$500,000, and -0.15 at \$1 million, where it becomes **negative** (a tail that "stops") although we know that the true tail is very heavy ($\xi=0.55$). At that threshold only 49 excesses are left: the uncertainty band of $\hat\xi$ is wide, and the result is not reliable.

![Left, the mean excess above a threshold; right, the estimated tail index against the threshold, with its uncertainty band.](figures/ch06-gpd.png)

The price of the highest layer depends on this choice. With thresholds of \$300,000, \$500,000 and \$1 million, the price of "\$2M xs \$2M" is \$0.83, \$1.02 and \$0.93 million respectively, while the truth is \$1.42 million. **None** of these figures is wrong as a calculation: they reflect the uncertainty of the model, which should be stated rather than hidden.

```python hide
u = 5e5
excesses = claims["amount"].values[claims["amount"].values > u] - u
xi, _, beta = stats.genpareto.fit(excesses, floc=0)
lam_u = T.exceedance_rate(claims, u)
NUM("xi5", xi); NUM("beta5", beta); NUM("n5", len(excesses)); NUM("lam5", lam_u)
gp = np.array([T.gpd_price(a, L, u, xi, beta, lam_u) for a, L in T.LAYERS])
for i in range(3):
    NUM(f"gpd{i+1}", gp[i])
# numerical check of the closed formula
S_ = lambda t: lam_u * (1 + xi * (t - u) / beta) ** (-1 / xi)
assert abs(integrate.quad(S_, 1e6, 2e6)[0] - T.gpd_price(1e6, 1e6, u, xi, beta, lam_u)) < 1.0
thr = []
for k, uu in enumerate([3e5, 5e5, 1e6]):
    xi_u, b_u, n_u = T.fit_gpd(claims, uu)
    lam_uu = T.exceedance_rate(claims, uu)
    thr.append(T.gpd_price(2e6, 2e6, uu, xi_u, b_u, lam_uu))
    if uu == 3e5: NUM("xi3", xi_u)
    if uu == 1e6: NUM("xi10", xi_u); NUM("n10", n_u)
    NUM(f"thr{k+1}", thr[-1])
assert T.fit_gpd(claims, 1e6)[0] < 0
T.fig_gpd(claims)
```
<!--output-->
```text
NUM xi5 0.4157030990878338
NUM beta5 312974.73440045136
NUM n5 177
NUM lam5 15.017448529033528
NUM gpd1 4112260.1147539737
NUM gpd2 2208253.7187681845
NUM gpd3 1017898.2896151409
NUM xi3 0.21721735728828923
NUM thr1 830060.1971589901
NUM thr2 1017898.2896151409
NUM xi10 -0.15275742739559262
NUM n10 49
NUM thr3 934019.0833610286
figure: ch06-gpd.png
```

Let us put all the estimates side by side, in millions of dollars a year at the 2025 level.

| Layer | Raw burning cost | Adjusted burning cost | Frequency × severity | GPD (threshold 500,000) | **Truth** |
|---|---:|---:|---:|---:|---:|
| \$0.5M xs \$0.5M | 3.19 | 4.07 | 4.11 | 4.11 | **4.47** |
| \$1M xs \$1M | 1.95 | 2.50 | 2.52 | 2.21 | **2.63** |
| \$2M xs \$2M | 0.78 | 1.01 | 1.00 | 1.02 | **1.42** |

Three remarks. The exposure correction is **essential**: the raw figure is far from all the others. The three corrected estimates are **close** to one another: they use the same data, and so share the same random noise. And they are **all below** the truth on the high layer. Is it a bias of the method, or the bad luck of these fifteen years? That is the question of the next section.

> 📒 **Practice.** Workbook, chapter 6: applications 6.4 and 6.5 and exercises 6.8 and 6.9.

### 6.2.4 Measuring the uncertainty: the same price could have been very different

Our fifteen years of observation are **one draw among many possible ones**. To measure the uncertainty of an estimate, we want to know what it would be on other draws. There are two ways to do it.

**The bootstrap by years.** We resample the **years** (with replacement): each year is one observation of the layer's annual loss. We redo the burning cost calculation on each resample, and read off an interval from 2.5% to 97.5%. We resample whole years rather than claims, because claims from the same year share the same exposure. Here is the interval for the three layers:

| Layer | Adjusted estimate | 95% interval (bootstrap) | Relative width |
|---|---:|---|---:|
| \$0.5M xs \$0.5M | \$4.07M | 3.45 to 4.65 | ± 15% |
| \$1M xs \$1M | \$2.50M | 1.77 to 3.20 | ± 29% |
| \$2M xs \$2M | \$1.01M | 0.56 to 1.54 | ± 49% |

The uncertainty **grows as we go up**, because the high layer is hit by few claims: in the history, only 15 claims exceed \$2 million. The truth, which lies inside all three intervals here, would not **necessarily** do so: "95%" is not "always".

**Replaying the experience under the truth.** Since we know the distribution that produced the data, we can relive the "fifteen years of observation" **300 times**, calculate the adjusted burning cost each time, and look at the spread. This is a luxury of simulation: in real life, there is only one history.

| Layer | Mean of the 300 estimates | Coefficient of variation | Share of estimates below the truth |
|---|---:|---:|---:|
| \$0.5M xs \$0.5M | \$4.46M | 8% | 51% |
| \$1M xs \$1M | \$2.63M | 16% | 50% |
| \$2M xs \$2M | \$1.42M | 31% | 51% |

The mean of the estimates is **close to the truth**: the method corrected for exposure is not biased. But its **typical error** is 8%, 16% and 31%: an error of -29% on the high layer (that of our sample) is therefore commonplace, about one standard deviation. A reinsurer and a cedent who agree on the price of the high layer are agreeing on a figure whose uncertainty is **of the same order as the loading they are negotiating**.

![Estimates of the annual loss of each layer: raw burning cost (gray), adjusted burning cost with its bootstrap interval (blue), GPD (violet). The orange line is the truth.](figures/ch06-layers.png)

```python hide
bo = {}
for i, (a, L) in enumerate(T.LAYERS):
    b = T.year_bootstrap(claims, a, L)
    lo, hi = np.percentile(b, [2.5, 97.5])
    bo[i] = (lo, hi)
    NUM(f"lo{i+1}", lo); NUM(f"hi{i+1}", hi); NUM(f"wid{i+1}", (hi - lo) / 2 / adj_[i])
    assert lo < true_[i] < hi
adj_rep, raw_rep = T.replay_experience(B=300, seed=99)
for i in range(3):
    NUM(f"rep_m{i+1}", adj_rep[:, i].mean()); NUM(f"rep_cv{i+1}", adj_rep[:, i].std() / adj_rep[:, i].mean())
    NUM(f"rep_b{i+1}", (adj_rep[:, i] < true_[i]).mean())
    assert abs(adj_rep[:, i].mean() / true_[i] - 1) < 0.05
assert (raw_rep.mean(axis=0) < 0.9 * true_).all()
T.fig_layers(claims)
```
<!--output-->
```text
NUM lo1 3449080.73171501
NUM hi1 4654501.648569675
NUM wid1 0.1479557214603465
NUM lo2 1769958.7052685146
NUM hi2 3204237.372732223
NUM wid2 0.28697245671799804
NUM lo3 556880.4336380843
NUM hi3 1538755.0039318036
NUM wid3 0.48687370860743734
NUM rep_m1 4463608.76584737
NUM rep_cv1 0.08356399631372441
NUM rep_b1 0.51
NUM rep_m2 2633540.309821422
NUM rep_cv2 0.16132541961776903
NUM rep_b2 0.49666666666666665
NUM rep_m3 1423896.1219389613
NUM rep_cv3 0.311095172759729
NUM rep_b3 0.51
figure: ch06-layers.png
```

> 💡 **A premium is an estimate.** With 15 years of data, the "price" of a high layer is a wide range. Reinsurers know this: that is why high layers are priced with **models**, **prudent assumptions** and **loadings**, and not with the observed average alone.

### 6.2.5 Catastrophes: little data, a lot of uncertainty

For catastrophes, the history is thinner still: **17 events in 40 years**. The price of a catastrophe layer rests almost entirely on the **tail model**.

We fit a Pareto distribution $P(X>x)=(x_m/x)^{\alpha}$ to the losses of the years with an event, with a minimum $x_m$ of \$2 million (the smallest observed loss is \$2.11 million). The maximum likelihood estimator of $\alpha$ is $\hat\alpha=n/\sum\ln(x_i/x_m)$, here 1.33, and the frequency of years with an event is 42.5%. The table compares the empirical estimate, the fitted distribution and the truth for three layers, in millions of dollars a year.

| Layer | Empirical | Fitted Pareto | Truth | Bootstrap interval |
|---|---:|---:|---:|---|
| \$5M xs \$5M | 0.46 | 0.39 | **0.54** | 0.11 to 0.89 |
| \$10M xs \$10M | 0.26 | 0.31 | **0.50** | 0.00 to 0.79 |
| \$20M xs \$20M | 0.39 | 0.24 | **0.46** | 0.00 to 1.17 |

The interval of the layer "\$10M xs \$10M" starts at **zero**: some resamples of 40 years have no loss at all in the layer. On these 40 years, the fitted distribution underestimates the tail ($\hat\alpha=1.33$ against a true value of 1.11): the exponent is overestimated, the tail looks lighter, the high layers are underpriced, and the empirical method errs in the same direction. With 17 points, a gap of this size is commonplace: **observations of extreme losses are rare by nature**, and a short sample usually does not contain the worst possible loss.

![Left, the tail of event losses (logarithmic scale): observations, fitted distribution and truth. Right, the annual loss of three catastrophe layers by method.](figures/ch06-cat.png)

For a catastrophe layer, people speak of **ROL** rather than of a percentage of premium. If the layer "\$10M xs \$10M" is sold at its pure price of \$0.50 million, its ROL is 5.0%, a payback period of 20 years: the cedent pays every year, and recovers the equivalent of one full limit, on average, only once in 20 years. The reinsurer has hardly more information than we do: it relies on **catastrophe models** (physical or statistical), which are beyond the scope of this book.

```python hide
alpha_hat, p_hat = T.pareto_cat(cat)
NUM("alpha_hat", alpha_hat); NUM("p_hat", p_hat); NUM("cat_min", c[c > 0].min())
tc, _, _ = T.cat_table(cat)
for i, r in tc.iterrows():
    for k, name in [("empirical", "c_emp"), ("pareto", "c_par"), ("true", "c_true"), ("ci_low", "c_lo"), ("ci_high", "c_hi")]:
        NUM(f"{name}{i+1}", r[k] * 1e6)
assert tc.loc[1, "ci_low"] < 0.01 and alpha_hat > 1 / 0.9
NUM("rol10", T.true_cat_price(1e7, 1e7) / 1e7); NUM("pb10", 1e7 / T.true_cat_price(1e7, 1e7))
T.fig_cat(cat)
```
<!--output-->
```text
NUM alpha_hat 1.333250441262545
NUM p_hat 0.425
NUM cat_min 2109901.0
NUM c_emp1 463070.8
NUM c_par1 387647.16679346614
NUM c_true1 542295.3174091016
NUM c_lo1 109966.73437500001
NUM c_hi1 893884.7518749988
NUM c_emp2 261668.25
NUM c_par2 307693.4386312195
NUM c_true2 502097.5209808957
NUM c_lo2 0.0
NUM c_hi2 785004.75
NUM c_emp3 390354.175
NUM c_par3 244230.47628552874
NUM c_true3 464879.3977783485
NUM c_lo3 0.0
NUM c_hi3 1171062.525
NUM rol10 0.05020975209808956
NUM pb10 19.916449657954978
figure: ch06-cat.png
```

> ⚠️ **When data are missing, the loading is not a luxury.** A catastrophe layer whose expected loss is known only to within a factor of two is bound to be sold with a large loading: it pays for the reinsurer's uncertainty as much as for its risk.

### 6.2.6 From the pure premium to the technical premium

The pure premium is the expected loss. The price charged by the reinsurer, the **technical premium**, adds a **loading** that covers expenses, the cost of capital and the margin. Here are two classic principles, both **illustrative** here (the parameters are those of an example, not those of a market):

- **The standard deviation principle**: $\pi=E[S]+k\,\sigma(S)$, where $S$ is the annual loss of the layer and $k$ a risk aversion coefficient (we take $k=0.15$).
- **The cost of capital principle**: the reinsurer ties up a capital $K$ to carry the risk (the unexpected loss at 99.5%, $K=\mathrm{VaR}_{99.5\%}(S)-E[S]$, see section 3.1) and requires a return of $i$ on this capital: $\pi=E[S]+i\,K$ (we take $i=8\%$).

To calculate them, we need the **distribution** of the layer's annual loss, not just its mean. We simulate it (20,000 years, Poisson number of claims, amounts drawn from the claims distribution):

| Layer | Expected loss | Standard deviation | 99.5% VaR | Capital $K$ | Premium (standard deviation) | Premium (cost of capital) |
|---|---:|---:|---:|---:|---:|---:|
| \$1M xs \$1M | \$2.61M | \$1.43M | \$7.04M | \$4.43M | \$2.82M (+8%) | \$2.96M (+14%) |
| \$2M xs \$2M | \$1.42M | \$1.49M | \$6.45M | \$5.03M | \$1.64M (+16%) | \$1.82M (+28%) |

The higher the layer, the larger the **relative risk** (the standard deviation exceeds the expected loss for the layer "\$2M xs \$2M"), and so the larger the relative loading. A single loading, expressed as a percentage of the pure premium, cannot suit both layers: we have to add 8% to the first and 16% to the second with the standard deviation principle, or 14% and 28% with the cost of capital. The loading follows the **risk**, not the premium.

That leaves the cost of **reinstatements** and any brokerage **commissions**, which come on top of the technical premium. So the final price is not a simple "average plus ten percent": it is a compromise between the reinsurer's model, its appetite, its available capital and the competition of the moment.

```python hide
for i, (a, L) in enumerate(T.LAYERS[1:], start=1):
    ch = T.true_annual_loss(a, L)
    E, sd, v = ch.mean(), ch.std(), np.percentile(ch, 99.5)
    K = v - E
    ps, pc_ = E + 0.15 * sd, E + 0.08 * K
    for name, val in [("l_e", E), ("l_s", sd), ("l_v", v), ("l_k", K), ("l_ps", ps), ("l_pc", pc_), ("l_cs", ps / E - 1), ("l_cc", pc_ / E - 1)]:
        NUM(f"{name}{i}", val)
    assert abs(E / T.true_price(a, L) - 1) < 0.05
    if i == 2: assert sd > E
```
<!--output-->
```text
NUM l_e1 2607840.6791623537
NUM l_s1 1434151.3677700786
NUM l_v1 7038184.331917357
NUM l_k1 4430343.652755003
NUM l_ps1 2822963.3843278657
NUM l_pc1 2962268.171382754
NUM l_cs1 0.08249073913311689
NUM l_cc1 0.13590841459465364
NUM l_e2 1418109.2190101612
NUM l_s2 1487054.2913062542
NUM l_v2 6452435.975533715
NUM l_k2 5034326.756523554
NUM l_ps2 1641167.3627060994
NUM l_pc2 1820855.3595320457
NUM l_cs2 0.15729264058492798
NUM l_cc2 0.2840022017507233
```

> ✅ **Key takeaways.** The pure premium of a layer is estimated from experience (burning cost, **to be adjusted for exposure and for inflation**, which layers amplify), from a tail distribution (GPD), or from exposure (exposure curve); these methods can be compared, but they share the same data. For high layers and catastrophes, the uncertainty is **of the same order as the loading**: it must be measured (bootstrap) and stated. The technical premium adds a loading proportional to the **risk** (standard deviation, cost of capital), not to the pure premium.

> 📒 **Practice.** Workbook, chapter 6: applications 6.3 to 6.8, exercises 6.6 to 6.10.
