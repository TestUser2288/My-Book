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

```python hide
cv_x = x.std() / x.mean()
xn = np.minimum(x, 5e5)
cv_xn = xn.std() / xn.mean()
cv_s = np.sqrt((1 + cv_x ** 2) / T.LAMBDA_2025)
cv_sn = np.sqrt((1 + cv_xn ** 2) / T.LAMBDA_2025)
NUM("cv_x", cv_x); NUM("cv_xn", cv_xn); NUM("cv_s", cv_s); NUM("cv_sn", cv_sn)
NUM("size_ratio", (1 + cv_x ** 2) / (1 + cv_xn ** 2))
# check of the variance formula by simulation (compound Poisson, claims drawn with replacement)
rng_v = np.random.default_rng(1)
N_sim = 4000
n_v = rng_v.poisson(T.LAMBDA_2025, N_sim)
S_v = np.bincount(np.repeat(np.arange(N_sim), n_v), weights=rng_v.choice(x, n_v.sum()), minlength=N_sim)
theory = np.sqrt((1 + (x.std() / x.mean()) ** 2) / T.LAMBDA_2025)
assert abs(S_v.std() / S_v.mean() / theory - 1) < 0.05, (S_v.std() / S_v.mean(), theory)
```
<!--output-->
```text
NUM cv_x 2.507895989003917
NUM cv_xn 1.5472716674533313
NUM cv_s 0.17100584439860636
NUM cv_sn 0.11668631277113
NUM size_ratio 2.1477418196681266
```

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

```python hide
X = np.array([30, 45, 80, 120, 250, 600, 900, 2000.])
V = np.array([200, 300, 500, 800, 1000, 2500, 3000, 5000.])
tau = np.maximum(0, 1 - 1000 / V)
assert X.sum() == 4025
assert abs((0.3 * X).sum() - 1207.5) < 1e-9 and abs(X.sum() - 0.3 * X.sum() - 2817.5) < 1e-9
assert abs((tau * X).sum() - 2560) < 1e-9 and abs(X.sum() - (tau * X).sum() - 1465) < 1e-9
assert np.allclose(T.layer(X, 500, 500), [0, 0, 0, 0, 0, 100, 400, 500]) and T.layer(X, 500, 500).sum() == 1000
T.fig_forms()
```
<!--output-->
```text
figure: ch06-forms.png
```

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

```python hide
L_ex, premium_ex = 500, 300
payments = T.layer(X, 500, 500)
cap, used, reinst, left = 2 * L_ex, 0.0, 0.0, L_ex             # one reinstatement: at most L to restore
for p in payments[payments > 0]:
    p = min(p, cap - used)
    restored = min(p, left)
    reinst += premium_ex * restored / L_ex
    left -= restored
    used += p
assert abs(reinst - 300) < 1e-9 and used == 1000
NUM("reinst", reinst)
assert abs(max(0, 4025 - 3500) - 525) < 1e-9
```
<!--output-->
```text
NUM reinst 300.0
```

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
