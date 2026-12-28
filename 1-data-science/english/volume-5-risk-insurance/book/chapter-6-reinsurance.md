# Chapter 6: ➕ Foundations of Reinsurance and Its Pricing

> "To reinsure is to buy peace of mind. Its price can be calculated, and above all it can be argued over."

> 🧭 **Additional chapter.** It can be read without the rest of the volume, but it assumes you know heavy-tailed severity (Volume II, section 6.5), VaR and expected shortfall (section 3.1) and regulatory capital (section 4.2). Chapter 7 does not depend on it.

A mutual insurer has a job that is simple to state: pool risks so that everyone bears a predictable share of a hazard they could not carry alone. But the mutual insurer is itself exposed to a hazard that it cannot dilute forever: **a few very large claims** (a fire that destroys a warehouse, a storm that hits a whole region on the same day) can by themselves tip a year into the red, or even threaten its solvency. **Reinsurance** is insurance for insurers: the mutual insurer (the **cedent**) transfers part of its risks to a **reinsurer**, in exchange for a premium.

This chapter answers three questions, in the order in which a cedent asks them.

## The path through this chapter

| Section | Question | What you will be able to do |
|---|---|---|
| **6.1 Principles and forms** | How does a treaty share claims between cedent and reinsurer? | Tell **proportional** from **non-proportional**, calculate by hand what each form cedes, read a clause (retention, limit, reinstatement). |
| **6.2 Pricing a treaty** | How much is a layer of large claims worth? | Estimate a pure premium by burning cost, by a tail distribution (GPD) and by exposure; **quantify the uncertainty**; go from the pure premium to the technical premium. |
| **6.3 Choosing a cover** | What do we gain by reinsuring, and at what price? | Simulate the annual loss, compare programs by the **cost of one dollar of capital saved**, look at counterparty risk and at covers that run out. |

The common thread is that of the whole volume: **put a number on a risk, then prove that the number holds**. Here the proof is hard, because the reinsured risk is precisely the one for which we have **the fewest observations**: we are talking about claims that happen once in five years, once in twenty years. You will see that a correct estimate can be off by 10%, by 30%, or by much more on a high layer, **without any calculation being wrong**.

## The data of the chapter

> 📦 **Data.** Two **simulated** files, with no link to any real company.
> - `large_claims.csv`: 2,898 fire claims of the mutual insurer over 15 years (2010 to 2024), with the accident year and the amount in \$. The number of claims grows by about 3% a year, because the portfolio is growing.
> - `annual_cat.csv`: the annual loss due to **catastrophic events** over 40 years (1985 to 2024), in \$, with many years at zero.
>
> As always, the data are made by a program: we **know the truth** (the distribution of claims, the distribution of catastrophes, the growth rate), and we will reveal it as the studies go along, to judge the estimates. In practice, it is never known.


The claims can be summarized in a few lines:

```python
claims, cat = T.load()
print(claims["amount"].describe().round(0))
```
<!--output-->
```text
count       2898.0
mean      115984.0
std       290925.0
min          189.0
25%        10088.0
50%        30118.0
75%        86846.0
max      4310320.0
Name: amount, dtype: float64
```

The median claim is \$30,118, the mean claim \$115,984: **the mean is almost four times the median**, the sign of a very skewed distribution. The 177 claims above \$500,000 (6.1% of the claims) make up 53% of the total amount; the largest reaches \$4,310,320. Catastrophes are rarer still: 17 years out of 40 saw an event, and the worst one cost \$35,614,167. These are the tails that reinsurance comes to cover, and they are what makes its price uncertain.

> ⚠️ **Two reading conventions.** Layers are written "**limit xs retention**" ("xs" stands for "in excess of"): "\$1M xs \$1M" is the layer that pays the part of a claim lying **between \$1 million and \$2 million**. And every amount "at the 2025 level" refers to the **expected exposure of the year 2025** (about 249 claims a year, against 160 in 2010).


## 6.1 Principles and forms of reinsurance

Before pricing a treaty, we need to understand what it does: who pays what, when, and in what proportion. This section sets out the vocabulary, shows **why** a cedent reinsures (it is a matter of variance and capital, not of the mean), then describes the two big families of treaties by calculating, **by hand**, what each one cedes on eight claims.

### 6.1.1 Why reinsure?

A cedent does not reinsure to lower its average cost: on average, reinsurance **costs money** (the reinsurer charges its expenses and a margin). It reinsures for three reasons that have to do with the **spread** of its result.

**Stabilizing the result.** A year in which a single claim makes up a quarter of the annual loss is an unpredictable year. Managers, members, the regulator and rating agencies prefer a result that does not depend on a stroke of bad luck.

**Gaining capacity.** An insurer can accept a \$50 million risk only if a total loss does not wipe it out. By ceding the part that exceeds what it can carry, it accepts larger risks, and so wins customers.

**Saving capital.** Regulatory capital (section 4.2) and economic capital depend on the tail of the loss distribution. Transferring the tail to the reinsurer reduces the capital tied up. We will measure this in 6.3.

The vocabulary comes down to a few words. The **cedent** is the direct insurer that cedes; the **reinsurer** accepts the cession; the **retrocessionaire** reinsures the reinsurer. A **treaty** automatically covers a whole portfolio under agreed rules; a **facultative** cover protects a single risk, negotiated case by case. **Gross** amounts are those of the cedent before reinsurance, **net** amounts those after it. The **ceded premium** is what the cedent pays, the **recoveries** what the reinsurer pays back.

#### A quick look at the variance

Why does reinsurance act mainly on large claims? Because that is where the variance of the annual loss comes from. Let $S=X_1+\dots+X_N$ be the annual loss, where the number of claims $N$ follows a Poisson distribution with mean $\lambda$ and the amounts $X_i$ are independent and identically distributed, with mean $\mu$.

> 📐 **Variance of the annual loss.** By the law of total expectation, $E[S]=\lambda\mu$. By the law of total variance,
> $$\begin{aligned}\operatorname{Var}(S)&=E[\operatorname{Var}(S\mid N)]+\operatorname{Var}(E[S\mid N])=E[N]\operatorname{Var}(X)+\operatorname{Var}(N)\,\mu^2\\&=\lambda\bigl(\operatorname{Var}(X)+\mu^2\bigr)=\lambda\,E[X^2],\end{aligned}$$
> since $E[N]=\operatorname{Var}(N)=\lambda$ for a Poisson distribution. The **coefficient of variation** of the annual loss is therefore
> $$\mathrm{CV}(S)=\frac{\sqrt{\lambda E[X^2]}}{\lambda\mu}=\sqrt{\frac{1+\mathrm{CV}(X)^2}{\lambda}}.$$

There are two lessons here. First, with $\lambda$ claims a year, the CV decreases like $1/\sqrt\lambda$: **quadrupling** the portfolio only **halves** the relative uncertainty. Second, the CV depends on the **CV of a single claim**: a heavy tail (a gigantic $E[X^2]$) cancels the benefits of pooling.

Let us apply this to our claims. The CV of a single claim is 2.51; with 249 expected claims, the CV of the gross annual loss is 17.1%. If the cedent **caps** each claim at \$500,000 (which is what an excess of loss cover with a \$500,000 retention and no upper limit would do), the CV of a net claim falls to 1.55, and that of the annual loss to 11.7%. To get the same regularity **without** reinsurance, the portfolio would have to be **2.1 times larger**.


> 💡 **To reinsure is to cut the tail.** The law of large numbers protects against small claims (they offset one another), not against large ones (they dominate the variance). Reinsurance is the tool that tackles exactly what pooling cannot do.

### 6.1.2 Proportional treaties

In a **proportional** treaty, cedent and reinsurer share **both premiums and claims, in the same proportion**. There are two variants.

**Quota share.** The cedent cedes a fixed percentage $\alpha$ of **every** risk: premium $\alpha P$, claim $\alpha X$. The reinsurer also pays the cedent a **ceding commission** (a percentage of the ceded premium), which covers the acquisition and administration expenses the cedent has incurred. The sharing is simple, with no negotiation over claims: the reinsurer "follows the fortunes" of the cedent.

**Surplus share.** The cedent sets a **retained line** $R$, the maximum amount it keeps on one risk. For a risk with sum insured (value exposed) $V_i$, it cedes the fraction
$$\tau_i=\max\Bigl(0,\;1-\frac{R}{V_i}\Bigr)$$
of that risk, with the same fraction of the premium and of every claim on that risk. Small risks ($V_i\le R$) stay entirely with the cedent; large ones are shared. The treaty thus makes the net portfolio **more homogeneous**: no risk exceeds $R$ in value exposed.

#### An example worked by hand

Eight claims of the year (in thousands of dollars), each on a risk whose sum insured is known:

| Claim | Sum insured | 30% quota share: ceded | Cession rate (retained line 1,000) | Surplus share: ceded | 500 xs 500: ceded |
|---|---:|---:|---:|---:|---:|
| 30 | 200 | 9 | 0% | 0 | 0 |
| 45 | 300 | 13.5 | 0% | 0 | 0 |
| 80 | 500 | 24 | 0% | 0 | 0 |
| 120 | 800 | 36 | 0% | 0 | 0 |
| 250 | 1,000 | 75 | 0% | 0 | 0 |
| 600 | 2,500 | 180 | 60% | 360 | 100 |
| 900 | 3,000 | 270 | 66.7% | 600 | 400 |
| 2,000 | 5,000 | 600 | 80% | 1,600 | 500 |
| **Total: 4,025** | | **1,207.5** | | **2,560** | **1,000** |

With the 30% quota share, the cedent keeps 2,817.5: every claim is reduced by 30%, and **the shape of the distribution does not change**, only its scale. With the surplus share and its retained line of 1,000, it cedes more (2,560) and keeps 1,465: the treaty takes mostly from the large risks, and therefore from the large claims. For the claim of 600, for example, the risk was worth 2,500; the cedent keeps $1{,}000/2{,}500=40\%$ of it and so cedes $60\%\times600=360$.

![Three ways of sharing the same eight claims. In blue, the part kept by the cedent; in orange, the part ceded.](figures/ch06-forms.png)


> ⚠️ **A quota share does not reduce relative risk.** It cuts the maximum loss in dollars by 30%, but the claim of 2,000 remains, on the scale of the year, the claim that dominates. It is mainly used to **relieve capital** and to **finance growth** (the commission). To cut the tail, you need a treaty that is triggered **by large amounts**.

### 6.1.3 Non-proportional treaties

In a **non-proportional** treaty, the reinsurer pays only **the part of the claims that exceeds a threshold**, and the premium is no longer a percentage of the original premium: it has to be priced (section 6.2).

**Per risk excess of loss.** The layer "$L$ xs $a$" has a **retention** $a$, also called the attachment point (the amount the cedent always keeps), and a **limit** $L$ (the most the reinsurer pays per claim). For a claim $X$, the reinsurer pays
$$R(X)=\min\bigl(\max(X-a,\,0),\;L\bigr),$$
and the cedent keeps $X-R(X)$. On our eight claims, the layer "500 xs 500" pays $100$ for the claim of 600, $400$ for the one of 900, and $500$ (the full limit) for the one of 2,000: **1,000 in all**, a quarter of the total, although it comes into play on only three claims.

**Per event excess of loss** (catastrophe cover, or cat XL). The mechanism is the same, but the claim is now **the sum of the losses from one event** (a storm, a flood) over all the policies affected, within a time window specified by the clause. It covers accumulation, not the individual claim.

**Stop-loss** covers the **total annual loss**, or the loss ratio, beyond a threshold. With a premium of 4,500 and a "1,000 xs 3,500" cover, a year with 4,025 of claims costs the reinsurer $4{,}025-3{,}500=525$.

**Annual limit and reinstatement clauses.** A layer with limit $L$ cannot be used without end. An **annual aggregate limit** caps the total paid over the year, often at $(1+k)L$, where $k$ is the number of **reinstatements**: after a claim that uses up part of the limit, the cover is **restored**, in exchange for a **reinstatement premium**, usually proportional to the part of the limit used (*pro rata as to amount*).

Let us see it on the layer "500 xs 500", with an annual premium of 300 (an amount chosen for the example) and **one** reinstatement at 100%, pro rata as to amount. The three claims hit the layer for $100$, $400$ then $500$. The first two use up $500$ of the limit in total, which is restored: reinstatement premium $300\times100/500=60$, then $300\times400/500=240$, that is, **300**. For the third, the only reinstatement available is exhausted: the claim is paid (the annual limit is $2\times500=1{,}000$, now reached), but nothing is restored. The year's balance: recoveries $1{,}000$, cost of the protection $300+300=600$, **net gain 400**.


The price of a layer is often expressed in one of two ways. The **premium rate** divides the layer's premium by the cedent's **original premium** (the premium of the business covered). The **rate on line** (**ROL**) divides the premium by the **limit** $L$; its inverse, the **payback period**, is the number of years of premium needed to pay for one total loss of the layer. A ROL of 5% corresponds to a payback of 20 years: this is the language of catastrophe layers, which are rarely hit.

| | Proportional | Non-proportional |
|---|---|---|
| Sharing | premiums and claims, same proportion | the claims beyond a threshold |
| Effect on the variance | reduces the scale, not the shape | **cuts the tail** |
| Price | proportion of the original premium (± commission) | priced from exposure and experience (6.2) |
| Interests | aligned: the reinsurer follows the cedent | the cedent keeps the frequency; the reinsurer carries the severity |
| Typical use | financing growth, relieving capital | protecting against large claims and accumulations |

### 6.1.4 Reading a reinsurance program

A cedent rarely buys a single treaty. It stacks **layers**: a quota share or a small "working" excess of loss at the bottom (hit several times a year), per risk excess of loss covers in the middle, a catastrophe cover at the top, sometimes a stop-loss above everything. The **net retention** is what stays with the cedent below the first layer; each layer is sold to one or more reinsurers, who share it between them.

There are three precautions to keep in mind when you read a program.

**The definition of what is covered.** An "event" (a catastrophe) is defined by a period and an area; two storms ten days apart may count as one or as two. **Exclusions** (war, nuclear risks, cyber…) limit the actual cover. **Basis risk** is the gap between what the cedent suffers and what the contract pays.

**The calendar.** A claim that occurs in 2025 may be paid in 2029. Reinsurance recoveries are therefore part of **reserving** (chapter 2, section 2.3): we set reserves for the gross claims **and** for the share that will come back from the reinsurer.

**The strength of the reinsurer.** Reinsurance turns an insurance risk into a **counterparty risk**: the claim on the reinsurer has value only if the reinsurer pays. We will put a number on it in 6.3.4.

> ✅ **Key takeaways.** A proportional treaty shares everything pro rata and relieves capital; a non-proportional treaty pays only the claims that exceed a retention, and cuts the tail of the distribution. The variance of the annual loss comes from the large claims: that is where reinsurance is most effective. A layer is described by its **retention**, its **limit**, its **reinstatements** and its **annual aggregate limit**.

> 📒 **Practice.** Workbook, chapter 6: applications 6.1 and 6.2, exercises 6.1 to 6.5.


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


> ✅ **Key takeaways.** The pure premium of a layer is estimated from experience (burning cost, **to be adjusted for exposure and for inflation**, which layers amplify), from a tail distribution (GPD), or from exposure (exposure curve); these methods can be compared, but they share the same data. For high layers and catastrophes, the uncertainty is **of the same order as the loading**: it must be measured (bootstrap) and stated. The technical premium adds a loading proportional to the **risk** (standard deviation, cost of capital), not to the pure premium.

> 📒 **Practice.** Workbook, chapter 6: applications 6.3 to 6.8, exercises 6.6 to 6.10.


## 6.3 Choosing a cover

Knowing how to price a layer does not tell us whether to buy it. This section takes the side of the **cedent**: it simulates the annual loss, measures how much volatility and capital each reinsurance program removes, and compares this with its cost. It ends with what can go wrong: a reinsurer that does not pay, a cover that runs out, a price that looks too good.

### 6.3.1 The cedent's model

To compare programs, we need a **model of the cedent's annual result**. Ours is simple on purpose:

- the number of claims in the year follows a Poisson distribution with mean 249 (2025 exposure level);
- each amount is drawn with replacement from the observed claims (we use the **empirical** distribution, not the truth);
- the original premium $P$ is set so that expected claims are **70%** of $P$, expenses **25%** and the expected margin **5%**;
- the gross annual result is $R=0.75\,P-S$, where $S$ is the gross annual loss.

We measure a program with four quantities: the **mean** and the **standard deviation** of the result, the **probability of ruin** (a result below $-C_0$, with a starting capital $C_0$ of \$8 million), and the **unexpected loss** $K=E[R]-q_{0.5\%}(R)$, the capital to hold in order to absorb a 1-in-200 year. $K$ is a simplified version of regulatory capital (99.5% VaR over one year, section 4.2); VaR and expected shortfall are covered in detail in section 3.1.

```python
simu = T.simulate(N=20000, seed=2026)          # 20,000 years at the 2025 exposure level
premium = simu["gross"].mean() / 0.70          # claims 70%, expenses 25%, margin 5%
gross_result = 0.75 * premium - simu["gross"]  # premium net of expenses, minus the claims
K0 = gross_result.mean() - np.percentile(gross_result, 0.5)
print(f"premium ${premium/1e6:.1f}M  mean result {gross_result.mean()/1e6:.2f}  standard deviation {gross_result.std()/1e6:.2f}  K {K0/1e6:.1f}")
```
<!--output-->
```text
premium $41.3M  mean result 2.06  standard deviation 4.95  K 14.3
```

The original premium is \$41.3 million; the mean result is \$2.06 million (5% of the premium), with a standard deviation of \$4.95 million, **more than twice the expected result**: about one year in three shows a loss. One year in 200, the result falls to -\$12.2 million, which gives a $K$ of \$14.3 million. With a capital of \$8 million, the one-year probability of ruin is 3.0%.

> ⚠️ **Limits of the model.** The claims are drawn **from those already observed**: a simulated year cannot contain a claim larger than the largest one observed (\$4,310,320). The tail is therefore **truncated**, and the capital figures below are **minimums**. Nor do we simulate any catastrophic event at this stage (that is the subject of 6.3.3).

### 6.3.2 Comparing programs

Five programs are compared with the case without reinsurance. The prices are **assumptions made for the example**, not quotes: for the excess of loss covers, the premium is the simulated expected recoveries multiplied by $1+$ a loading; for the quota share, the ceded premium is 20% of $P$ and the ceding commission is 25% of the ceded premium (it covers the expenses, see 6.1.2).

| Program | Loading | Annual cost | Standard deviation | $K$ | Capital saved | Cost per \$ saved | Ruin at \$8M |
|------------------------|------------:|----------:|-----------:|----------:|----------:|----------:|--------:|
| None | | | \$4.95M | \$14.25M | | | 3.0% |
| XL \$0.5M xs \$0.5M | 30% | \$1.23M | \$3.89M | \$11.35M | \$2.90M | 0.42 | 2.0% |
| XL \$1M xs \$1M | 35% | \$0.88M | \$3.92M | \$11.25M | \$3.00M | 0.29 | 1.5% |
| XL \$2M xs \$2M | 50% | \$0.50M | \$4.38M | \$12.44M | \$1.82M | 0.27 | 2.0% |
| 20% quota share | commission 25% | \$0.41M | \$3.96M | \$11.40M | \$2.85M | 0.14 | 1.3% |
| Stop-loss \$10M xs \$38M | 40% | \$0.04M | \$4.70M | \$9.22M | \$5.03M | 0.008 | 0.0% |

The **annual cost** is the premium paid minus the expected recoveries: it is the **reinsurer's margin**, what the cedent gives up on average to reduce its risk. The **cost per dollar saved** divides this cost by the capital released ($K$ without reinsurance minus $K$ with it).

![Left, the distribution of the annual result without reinsurance and with three programs. Right, the cost of each program and the capital it saves; the dashed line marks the break-even point for a cost of capital of 8%.](figures/ch06-programs.png)

There is a lot to learn from this table.

**"Working" layers are expensive for what they do.** "\$0.5M xs \$0.5M" is hit about fifteen times a year: the cedent pays a premium of \$5.3 million to recover \$4.1 million on average, that is, an almost certain exchange of money for money, **minus** a loading of \$1.23 million. It releases \$2.9 million of capital, a cost of \$0.42 per dollar saved.

**The quota share is the cheapest of the "general" protections**, because the 25% ceding commission pays back exactly the cedent's expenses: the cost comes down to the share of the expected margin that the cedent hands over to the reinsurer (20% of \$2.06 million, that is, \$0.41 million). It reduces the risk in the same proportion as the cession (20%), but does not target the tail.

**The stop-loss is by far the most efficient per dollar**, because it protects only the extreme (it is triggered in 4.1% of years), exactly where $K$ is located. But it is also the most **fragile**: its price rests on the tail of the distribution, the part we know least well (6.2.4), and a reinsurer will rarely sell it at a loading as low as the assumed 40%.

Differences between similar programs should be read with caution. With 20,000 simulated years, the 0.5% quantile rests on 100 years; its standard error, estimated by bootstrap, is \$0.30 million. A difference in $K$ of a few tenths of a million dollars is not significant.


#### How much should the protection cost?

If the cedent thinks **only** in terms of the cost of capital (one dollar of capital tied up costs it 8% a year), a protection is worth its price when $\text{cost}\le 8\%\times\text{capital released}$. For the three excess of loss covers, this corresponds to **break-even** loadings of 6%, 10% and 15% of the pure premium, far below the assumed loadings (30%, 35%, 50%). **On the cost of capital alone, these layers do not pay for themselves.** So why buy them?

Because the cost of capital is not the only reason. The cedent also buys:

- **stability** (the standard deviation of the result): a listed cedent, a mutual insurer answerable to its members, a company that has to pay regular dividends all value a less volatile result;
- compliance with a **constraint**: a solvency ratio to maintain (section 4.2), a rating to preserve, a probability of ruin not to exceed (the "ruin" column of the table); in this case, it is the **constraint** that sets the need for reinsurance, and the cost is the price of compliance;
- **capacity** to underwrite larger risks, whose margin makes up for the cost.

> 💡 **A program is judged on a table, not on a single number.** Cost, volatility, capital, ruin: we look at all four, and decide according to what really constrains the cedent. A program that saves a lot of capital at a high cost is "good" only if capital really is scarce.

> 📒 **Practice.** Workbook, chapter 6: application 6.9 and exercises 6.11 and 6.12.

### 6.3.3 What about catastrophes?

Let us now add the annual loss from catastrophic events. We draw it in **three ways**, all of which we met in 6.2.5: by sampling with replacement from the 40 **observed** years, from the **fitted Pareto** distribution ($\hat\alpha=1.33$), and under the **truth** ($\alpha=1.11$).

The reinsurer offers a **tower** of three layers: \$5M xs \$5M, \$10M xs \$10M and \$20M xs \$20M, which covers event losses up to \$40 million. We assume that its price is **1.5 times the expected loss under the truth** (the reinsurer has catastrophe models): \$2.26 million a year. The cedent, for its part, judges the value of the tower with **its own** catastrophe model.

| The cedent's view of catastrophes | Mean cat loss | 99.5% cat loss | $K$ without tower | $K$ with tower | Capital saved | Cost per \$ saved |
|------------------------------|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|
| Observed years (resampling) | \$2.7M | \$35.6M | \$37.1M | \$15.1M | \$22.0M | 0.05 |
| Fitted Pareto | \$2.8M | \$47.2M | \$44.7M | \$18.2M | \$26.6M | 0.05 |
| **Programmed truth** | \$5.7M | \$114.2M | \$108.0M | \$74.5M | \$33.5M | 0.02 |

Three observations. First, **catastrophes dominate everything**: with them, $K$ goes from \$14.3 million to \$37.1 million even in the most optimistic view, almost the level of the premium (\$41.3 million): the cedent of our example **cannot carry** this risk without reinsurance. Second, **the cedent's view changes the value of the tower**: with the observed years alone, the tower seems to cost \$0.05 per dollar of capital released; with the truth, \$0.02. Short data make the protection look **less attractive than it is**, because they underestimate the tail (6.2.5). Finally, even with a tower up to \$40 million, the remaining capital is \$74.5 million under the truth: **above \$40 million, the cedent carries everything**, and a single \$100 million event is enough to ruin the portfolio. A tower is sized on what you are prepared to lose, not on what the data show.


### 6.3.4 Counterparty, exhaustion and prices that are too low

Reinsurance moves risk; it does not remove it. Three weak points deserve a number.

#### Counterparty risk

A claim on a reinsurer has value only if the reinsurer pays. Let us simulate the **stop-loss** of the previous table in three worlds: a reinsurer that is **always solvent**; a reinsurer that defaults with a probability of 0.5% a year, **independently** of the claims, and then pays only half of the recoveries; and a reinsurer that defaults with a probability of 10% **precisely in the years when the gross loss exceeds its 99th percentile** (a default linked to a major event, which often strikes several cedents at once).

| World | Probability of ruin at \$8M |
|---|---:|
| No reinsurance | 2.98% |
| Reinsurer always solvent | 0.04% |
| Independent default (0.5% a year) | 0.05% |
| Default linked to large losses (10% in the worst 1%) | 0.14% |

An **independent** default changes the result little (ruin stays close to 0.05%). A default **correlated with the claims** (0.14%) multiplies the probability of ruin by 3.2 compared with the perfect case: the reinsurer is missing **when we need it most**. This is **wrong-way risk**. The remedies are **diversification** across reinsurers, a minimum **rating** requirement, the posting of **collateral**, and termination clauses in the event of a downgrade.

#### Running out of cover

Let us go back to the layer "\$2M xs \$2M". If it is sold with one **reinstatement** (annual limit of \$4 million, that is, twice the limit), the annual loss of the layer reaches this cap in 7.7% of years. With no reinstatement (cap of \$2 million), the cover runs out in 36.6% of years, and **the share of expected losses that is not covered** is 26%: the annual limit takes out of the layer's price what it takes out of the cover.

#### A price that is too low

A reinsurance offer that is cheaper than the others may be a bargain or a hidden risk. The points to check are always the same:

> ⚠️ **When the price is too good, find out where the risk has gone.**
> 1. **An annual limit that is too low**: with no reinstatement, the layer "\$2M xs \$2M" covers only 74% of expected losses; compare its price with that of a layer that can be reinstated.
> 2. **A narrow definition of the event** (a window that is too short, a restricted area): the layer is not triggered when the cedent needs it.
> 3. **Exclusions** nobody has put a number on, which take the costly scenarios out of scope.
> 4. **A weak rating** of the reinsurer, or a panel of reinsurers that is too concentrated: counterparty risk.
> 5. **A price driven by the cycle**: in a soft market, the price falls below its sustainable level, then climbs back sharply; what is cheap this year is expensive to renew.
> 6. **Basis risk**: the trigger index does not follow the cedent's actual losses.


### 6.3.5 A method for deciding

> 🧭 **In practice: choosing a cover.**
> 1. **State what the constraint is**: solvency ratio, acceptable probability of ruin, volatility of the result, underwriting capacity. Without a clear constraint, the cost of capital alone almost always concludes "do not reinsure".
> 2. **Model the gross annual loss** (frequency × severity, catastrophes separately) and say what the model cannot do (truncated tail, few observations).
> 3. **Put numbers on each program**: expected cost, standard deviation, capital saved, ruin, **cost per dollar of capital saved**.
> 4. **Test the sensitivity**: to the tail (observed view against fitted view), to the loading, to the threshold, to future exposure.
> 5. **Look at the counterparty**: rating, concentration, correlation with the claims.
> 6. **Read the clauses**: retention compared with capital (if the retention exceeds what the capital can absorb, the cedent is ruined before the cover comes into play), annual limits, reinstatements, definitions.
> 7. **Reassess every year**: exposure grows, market prices move, models age (section 3.4 for the validation of these models).

> ✅ **Key takeaways.** A reinsurance program is judged on **four criteria**: cost, volatility, capital, constraint. On the cost of capital alone, low layers rarely pay for themselves; the value of reinsurance lies in the **constraint** it makes it possible to meet. Short data **underestimate the tail**: catastrophe protection is worth more than the observations suggest. A reinsurer is a **counterparty** (above all if its default is correlated with the claims), and a low annual limit takes out of the cover what it takes out of the price.

> 📒 **Practice.** Workbook, chapter 6: applications 6.9 and 6.10, exercises 6.11 and 6.12.


## Chapter 6 summary

You can now:

- **explain** why a cedent reinsures: not to lower its average cost, but to **stabilize** its result, gain **capacity** and **save capital**; and why the variance of the annual loss comes from the large claims, which pooling does not smooth out (a gross coefficient of variation of 17.1%, and 11.7% once claims are capped at \$500,000);
- **tell** **proportional** treaties (quota share, surplus share: same proportions of premiums and claims) from **non-proportional** ones (excess of loss "limit xs retention", per event, stop-loss), calculate by hand what each one cedes on eight claims (1,207.5, 2,560 and 1,000 out of 4,025), and read the **reinstatements**, the **annual aggregate limit**, the **premium rate** and the **ROL**;
- **estimate** the pure premium of a layer by the burning cost (**to be adjusted for exposure and inflation**), by a **GPD** tail distribution (with its closed formula) and by **exposure** (the curve $G(d)$);
- **measure the uncertainty** with the bootstrap by years, and know that the typical error of a price based on fifteen years of history is 8%, 16% and 31% for three higher and higher layers;
- **handle** catastrophes with little data (a Pareto distribution fitted on 17 events, layers whose expected loss is uncertain to within a factor of two), and go from the pure premium to the **technical premium** (standard deviation, cost of capital);
- **compare** programs on four criteria (cost, volatility, capital, ruin) through the **cost of one dollar of capital saved**, assess the effect of a catastrophe tower according to your view of the tail, and put numbers on **counterparty risk** and on a cover that **runs out**.

The chapter has put numbers on ideas that often stay qualitative.

| What we saw | Measured result |
|---|---|
| Raw burning cost against exposure-adjusted | underestimated by 26 to 45% without the adjustment |
| Indexing at 4% out of habit, when severity is stable | layers overestimated by 46 to 86% |
| GPD at the \$1 million threshold | $\hat\xi=-0.15$ (truth 0.55): threshold too high, too few points |
| Bootstrap on the layer \$2M xs \$2M | 95% interval from \$0.56 to \$1.54 million (truth 1.42) |
| Catastrophes: $\hat\alpha$ on 17 events | 1.33 against a true value of 1.11 |
| Cost per dollar of capital saved | stop-loss 0.008; quota share 0.14; excess of loss from 0.27 to 0.42 |
| Reinsurer's default linked to large losses | probability of ruin multiplied by 3.2 |

The thread of the chapter fits in one sentence: **the price of a protection is an uncertain estimate of a rare risk, and its value depends on what constrains the cedent**. The uncertainty of the price is of the same order of magnitude as the loading being negotiated; short data underestimate the tail; a cover is never stronger than the contract and the reinsurer behind it.

> ⚠️ **An honest reminder.** The claims and the catastrophes are **simulated**: we were able to compare the estimates with the truth, which nobody can do in practice. The loadings, the cost of capital (8%), the expense structure (25%) and the prices of the programs are **assumptions made for the example**, not market conditions. Catastrophe models, the modeling of dependence between lines of business, and the accounting and prudential treatment of reinsurance are beyond the scope of this chapter.

> 📒 **Practice.** Workbook, chapter 6: applications 6.1 to 6.10 (sharing eight claims between three treaties, coefficient of variation and retention, burning cost, exposure curve, GPD, bootstrap, catastrophe layer, risk loading, comparing programs, counterparty and exhaustion) and exercises 6.1 to 6.12.

Chapter 7 changes the subject: it connects what we **owe** (an insurer's liabilities) to what we **own** (its investments), with asset-liability management and portfolio theory.
