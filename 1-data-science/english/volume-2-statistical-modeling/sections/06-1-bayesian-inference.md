## 6.1 Bayesian inference and priors

> 💡 **Intuition.** A detective arrives at a crime scene with some **suspicions** ("the gardener has a criminal record"). Each clue (a fingerprint, an alibi) **shifts** those suspicions: some suspects become more likely, others less. At the end, the detective holds *updated* suspicions. Bayesian inference is exactly that, with numbers: we start from a *prior* distribution (the suspicions), we observe data (the clues), and we obtain a *posterior* distribution (the updated suspicions). And the **updating rule** is Bayes' theorem, which you have known since volume I (section 2.1).

### 6.1.1 Bayes' theorem, "parameter" version

In volume I, Bayes' theorem said: $P(A\mid B)=\dfrac{P(B\mid A)\,P(A)}{P(B)}$. Let us replace $A$ by "the parameter equals $\theta$" and $B$ by "we observed the data $y$":

$$\underbrace{p(\theta\mid y)}_{\text{posterior}}\;=\;\frac{\overbrace{p(y\mid\theta)}^{\text{likelihood}}\;\overbrace{p(\theta)}^{\text{prior}}}{\underbrace{p(y)}_{\text{normalizing constant}}}\;\propto\;p(y\mid\theta)\,p(\theta).$$

Three ingredients, three names to remember:

- the **likelihood** $p(y\mid\theta)$: *the same function* as in the maximum likelihood of volume I (section 3.2). It says how plausible the observed data are for each value of $\theta$;
- the **prior** distribution $p(\theta)$: what we believe about $\theta$ **before** seeing the data;
- the **posterior** distribution $p(\theta\mid y)$: what we believe **after**. This is *the* result of a Bayesian analysis: all the information about $\theta$ is contained in this distribution.

The symbol $\propto$ reads "proportional to": the denominator $p(y)=\int p(y\mid\theta)p(\theta)\,d\theta$ does not depend on $\theta$; its only job is to make the area under the curve equal to 1. **All of Bayesian work fits in this sentence: posterior = likelihood × prior, then normalize.**

> ⚠️ **The point that divides people.** For a frequentist, $\theta$ is an unknown constant: saying "$P(\theta>0.5)=0.98$" makes no sense, because $\theta$ either is greater than 0.5 or is not. For a Bayesian, probability measures **our degree of knowledge**, so it applies to $\theta$ too. This is not a quarrel about words: it changes which sentences we are allowed to say (6.1.4). In this book we take a pragmatic position: both approaches are tools, and the figures they give often agree when data are plentiful.

### 6.1.2 A tiny example, computed by hand

The owner sends a welcome offer to **10 new customers**. Seven of them order again within the year. Let $\theta$ be the probability that a customer with the offer buys again. What do we know about $\theta$?

**Likelihood.** If the customers are independent, the number $y$ of repurchases follows a binomial distribution $\mathrm{Bin}(10,\theta)$ (volume I, section 2.2):
$$p(y=7\mid\theta)=\binom{10}{7}\theta^{7}(1-\theta)^{3}.$$

**Prior.** The owner has no precise idea: all values of $\theta$ between 0 and 1 seem equally plausible ($p(\theta)=1$ on $[0,1]$).

To calculate by hand without an integral, let us look at only **eleven** possible values: $\theta\in\{0,\,0.1,\,0.2,\dots,1\}$, each with *prior* probability $1/11$. This is the **grid approximation**. All we have to do is multiply, then divide by the sum.

For example, for $\theta=0.7$: $\theta^{7}(1-\theta)^{3}=0.7^{7}\times0.3^{3}=0.0823543\times0.027=0.0022236$. (We can ignore the binomial coefficient $\binom{10}{7}$, which is the same for all values of $\theta$ and disappears when we normalize.) A spreadsheet (or a few lines of code) does the eleven calculations. Here is the result:

| $\theta$ | prior | likelihood (without the binomial coefficient) | posterior |
|---:|---:|---:|---:|
| 0.0 | 0.091 | 0 | 0.000 |
| 0.1 | 0.091 | 0.00000 | 0.000 |
| 0.2 | 0.091 | 0.00001 | 0.001 |
| 0.3 | 0.091 | 0.00008 | 0.010 |
| 0.4 | 0.091 | 0.00035 | 0.047 |
| 0.5 | 0.091 | 0.00098 | 0.129 |
| 0.6 | 0.091 | 0.00179 | 0.236 |
| **0.7** | 0.091 | **0.00222** | **0.293** |
| 0.8 | 0.091 | 0.00168 | 0.221 |
| 0.9 | 0.091 | 0.00048 | 0.063 |
| 1.0 | 0.091 | 0 | 0.000 |

The posterior probabilities do sum to 1 (that is the role of normalization), the most probable value is $\theta=0.7$ and the posterior mean is $0.667$.

```python hide
import numpy as np
import pandas as pd

theta = np.round(np.arange(0, 1.01, 0.1), 1)            # the 11 possible values
prior = np.full(11, 1 / 11)                              # prior: all equally plausible
likelihood = theta**7 * (1 - theta)**3                   # without the binomial coefficient
product = prior * likelihood
posterior = product / product.sum()                      # normalization: the sum is 1

tab = pd.DataFrame({"theta": theta, "prior": prior.round(3),
                    "likelihood": likelihood.round(5), "posterior": posterior.round(3)})
print(tab.to_string(index=False))
print("\nsum of the posterior probabilities:", posterior.sum().round(6))
print("most probable value:", theta[posterior.argmax()])
print("posterior mean     :", round((theta * posterior).sum(), 3))
```
<!--output-->
```text
 theta  prior  likelihood  posterior
   0.0  0.091     0.00000      0.000
   0.1  0.091     0.00000      0.000
   0.2  0.091     0.00001      0.001
   0.3  0.091     0.00008      0.010
   0.4  0.091     0.00035      0.047
   0.5  0.091     0.00098      0.129
   0.6  0.091     0.00179      0.236
   0.7  0.091     0.00222      0.293
   0.8  0.091     0.00168      0.221
   0.9  0.091     0.00048      0.063
   1.0  0.091     0.00000      0.000

sum of the posterior probabilities: 1.0
most probable value: 0.7
posterior mean     : 0.667
```

Reading the result: before the data, the eleven values are tied; afterwards, the probability concentrates around 0.7. The extreme values (0 and 1) are **ruled out**: 0 is impossible because we saw some repurchases, and 1 is impossible because we saw some customers who did not buy again. The most plausible value is the maximum likelihood one, $\hat\theta=7/10$, but the **posterior mean** is a little lower (the distribution spreads further on the low side than on the high side). We will soon see why.

### 6.1.3 The Beta distribution: the stroke of genius of conjugacy

Eleven values of $\theta$ is crude. With a continuum of values, we need an integral. Fortunately, here it can be computed **exactly**, thanks to a *prior* that is well matched to the likelihood.

**Definition.** The **Beta**$(a,b)$ distribution has the density, on $[0,1]$,
$$p(\theta)=\frac{\theta^{a-1}(1-\theta)^{b-1}}{B(a,b)},\qquad B(a,b)=\int_0^1\theta^{a-1}(1-\theta)^{b-1}d\theta .$$
Its mean is $\dfrac{a}{a+b}$. When $a=b=1$, it is the uniform distribution; as $a$ and $b$ grow, it tightens around its mean.

> 📐 **Theorem (Beta-binomial conjugacy).** If $\theta\sim\mathrm{Beta}(a,b)$ and if, given $\theta$, $y\sim\mathrm{Bin}(n,\theta)$, then
> $$\theta\mid y\;\sim\;\mathrm{Beta}(a+y,\;b+n-y).$$
>
> *Proof.* By Bayes' theorem, $p(\theta\mid y)\propto p(y\mid\theta)\,p(\theta)$, so
> $$p(\theta\mid y)\;\propto\;\theta^{y}(1-\theta)^{n-y}\cdot\theta^{a-1}(1-\theta)^{b-1}\;=\;\theta^{(a+y)-1}(1-\theta)^{(b+n-y)-1}.$$
> We recognize, **up to a constant**, the density of a $\mathrm{Beta}(a+y,\,b+n-y)$ distribution. Since a density is fully determined by its shape and by the condition "the area is 1", the missing constant can only be $1/B(a+y,b+n-y)$. $\square$

Statisticians say that the Beta distribution is **conjugate** to the binomial distribution: the *posterior* stays in the same family as the *prior*, and only the parameters change. The update boils down to an **addition**:

$$\boxed{a_{\text{post}}=a+\underbrace{y}_{\text{successes}},\qquad b_{\text{post}}=b+\underbrace{n-y}_{\text{failures}}.}$$

So we can see $a$ and $b$ as **pseudo-observations**: $\mathrm{Beta}(a,b)$ is the prior of someone who started from a flat prior and has already seen $a-1$ successes and $b-1$ failures. Our example: $\mathrm{Beta}(1,1)$, then $y=7,\ n=10$, so $\theta\mid y\sim\mathrm{Beta}(8,4)$, with mean $8/12\approx0.667$.

> 📐 **The posterior mean is a weighted average.** The posterior mean is
> $$\mathbb E[\theta\mid y]=\frac{a+y}{a+b+n}=\underbrace{\frac{a+b}{a+b+n}}_{w}\cdot\underbrace{\frac{a}{a+b}}_{\text{prior mean}}+\underbrace{\frac{n}{a+b+n}}_{1-w}\cdot\underbrace{\frac{y}{n}}_{\hat\theta_{\text{MLE}}}.$$
> It is a **compromise** between what we believed (the prior mean) and what the data say (the observed frequency), and the weight of the prior, $w=\frac{a+b}{a+b+n}$, **decreases** as $n$ increases. With 10 observations and a uniform prior ($a+b=2$), $w=2/12\approx0.17$: 17% prior, 83% data. That is why $0.667<0.7$: the uniform prior pulls the estimate slightly toward 0.5. With 1,000 observations, $w\approx0.002$: the prior has vanished.

Let us plot the three distributions (prior, normalized likelihood, posterior), and check along the way that the exact formula and the eleven-point grid give the same probabilities:

```python hide
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e1e0d9", "grid.linewidth": 0.6, "axes.facecolor": "#fcfcfb",
                     "figure.facecolor": "#fcfcfb", "savefig.facecolor": "#fcfcfb",
                     "legend.frameon": False, "font.size": 10})

# 1) do the grid and the exact distribution give the same thing?
exact = stats.beta(8, 4)
exact_grid = exact.pdf(theta) / exact.pdf(theta).sum()
print("grid probabilities   :", posterior.round(3))
print("Beta(8,4) renormalized:", exact_grid.round(3))
print("largest gap          :", np.abs(posterior - exact_grid).max().round(4))
print("exact mean           :", round(exact.mean(), 4), "=  8/12 =", round(8 / 12, 4))

# 2) the plot: flat prior, likelihood, posterior; and a posterior obtained with an informative prior
x = np.linspace(0, 1, 500)
fig, ax = plt.subplots(figsize=(7.2, 3.8))
lik = x**7 * (1 - x)**3
lik = lik / np.trapezoid(lik, x)                             # normalized likelihood (area = 1)
ax.plot(x, lik, color=ORANGE, lw=6, alpha=0.45, solid_capstyle="butt")
ax.plot(x, exact.pdf(x), color=BLUE, lw=2.0)
ax.plot(x, stats.beta(1, 1).pdf(x), color="#898781", lw=1.6, ls="--")
ax.plot(x, stats.beta(12, 8).pdf(x), color=VIOLET, lw=1.8, ls="-.")
ax.text(0.02, 1.12, "flat prior Beta(1, 1)", color="#52514e")
ax.text(0.995, 4.2, "posterior Beta(8, 4)\n= normalized\nlikelihood\n(superimposed)", color=BLUE, ha="right", va="top")
ax.annotate("with a Beta(5, 5) prior:\nposterior Beta(12, 8)", xy=(0.50, stats.beta(12, 8).pdf(0.50)), xytext=(0.02, 3.0),
            color=VIOLET, arrowprops={"arrowstyle": "-", "color": VIOLET, "lw": 0.8})
ax.set_xlabel(r"repurchase probability $\theta$")
ax.set_ylabel("density")
ax.set_ylim(0, 4.3)
plt.savefig("figures/ch06-bayes-10-customers.png", dpi=200, bbox_inches="tight")
plt.close()
```
<!--output-->
```text
grid probabilities   : [0.    0.    0.001 0.01  0.047 0.129 0.236 0.293 0.221 0.063 0.   ]
Beta(8,4) renormalized: [0.    0.    0.001 0.01  0.047 0.129 0.236 0.293 0.221 0.063 0.   ]
largest gap          : 0.0
exact mean           : 0.6667 =  8/12 = 0.6667
```

![With 7 repurchases out of 10: the flat prior (gray dashes); the normalized likelihood (thick orange) and the posterior Beta(8, 4) (blue), which are superimposed; with an informative Beta(5, 5) prior, the posterior Beta(12, 8) (violet, dash-dotted) is pulled toward 0.5.](figures/ch06-bayes-10-customers.png)

The largest gap between the grid and the exact distribution is zero to the precision shown (and the exact mean is indeed $8/12=0.6667$): the eleven-point grid was not so bad. Notice, in the plot, that the *posterior* and the normalized likelihood are **exactly superimposed**: with a flat prior, **the data speak for themselves** (the formula makes it obvious: multiplying by a constant does not change the shape). With an informative $\mathrm{Beta}(5,5)$ prior (that of someone who already believes in a rate close to 50%), the posterior $\mathrm{Beta}(12,8)$ has mean $12/20=0.60$: it is **pulled toward 0.5**, which is the compromise in the formula above.

> ✅ **Key takeaways (6.1.1 to 6.1.3).** Posterior $\propto$ likelihood $\times$ prior. With a Beta prior and binomial data, the posterior is a Beta whose parameters are obtained by **adding the observed successes and failures**. The posterior mean is a compromise between prior and data, in which the prior weighs less and less as data accumulate.

### 6.1.4 Comparing two groups: the distribution of the difference

Let us move on to the 2,000 customers. The welcome offer was given **at random** to half of them, so comparing the two groups is a genuine experiment (we will come back to this in chapter ➕ 7). Without the offer, 441 of the 985 customers bought again (44.77%); with the offer, 578 of the 1,015 (56.95%).

```python hide
customers = pd.read_csv("data/customers.csv")
counts = customers.groupby("welcome_offer")["repurchase_12m"].agg(customers="size", repurchases="sum")
counts["frequency"] = (counts["repurchases"] / counts["customers"]).round(4)
print(counts)
```
<!--output-->
```text
               customers  repurchases  frequency
welcome_offer                                   
0                    985          441     0.4477
1                   1015          578     0.5695
```

With a $\mathrm{Beta}(1,1)$ prior for each group, the two posteriors are $\mathrm{Beta}(1+y,\,1+n-y)$, that is:

| Group | Posterior | Mean | 95% credible interval |
|---|---|---:|---|
| without offer | $\mathrm{Beta}(442,\,545)$ | 0.4478 | [0.4169, 0.4789] |
| with offer | $\mathrm{Beta}(579,\,438)$ | 0.5693 | [0.5388, 0.5996] |


```python hide
post = {}
for group, row in counts.iterrows():
    a_post = 1 + row["repurchases"]
    b_post = 1 + row["customers"] - row["repurchases"]
    post[group] = stats.beta(a_post, b_post)
    low, high = post[group].ppf([0.025, 0.975])
    print(f"offer = {group}: posterior Beta({a_post:.0f}, {b_post:.0f}) | mean {post[group].mean():.4f} | "
          f"95% credible interval: [{low:.4f}, {high:.4f}]")
```
<!--output-->
```text
offer = 0: posterior Beta(442, 545) | mean 0.4478 | 95% credible interval: [0.4169, 0.4789]
offer = 1: posterior Beta(579, 438) | mean 0.5693 | 95% credible interval: [0.5388, 0.5996]
```

To answer *the* question ("does the offer increase the repurchase rate?"), we need the distribution of the **difference** $\delta=\theta_1-\theta_0$. It is not a Beta, but we can **simulate** it: draw many values of $\theta_1$ and $\theta_0$ from their posteriors, and compute their difference. This is the first appearance of Monte Carlo, which we study in depth in 6.2.

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(61)
S = 200_000
theta1 = stats.beta(579, 438).rvs(S, random_state=rng)   # with the offer
theta0 = stats.beta(442, 545).rvs(S, random_state=rng)   # without the offer
delta = theta1 - theta0

print(f"mean of the difference          : {delta.mean():.4f}")
print(f"95% credible interval           : [{np.percentile(delta, 2.5):.4f}, {np.percentile(delta, 97.5):.4f}]")
print(f"P(the offer raises repurchase)  : {(delta > 0).mean():.5f}")
print(f"P(the effect exceeds 5 points)  : {(delta > 0.05).mean():.4f}")
print(f"P(the effect exceeds 10 points) : {(delta > 0.10).mean():.4f}")
```
<!--output-->
```text
mean of the difference          : 0.1214
95% credible interval           : [0.0778, 0.1647]
P(the offer raises repurchase)  : 1.00000
P(the effect exceeds 5 points)  : 0.9993
P(the effect exceeds 10 points) : 0.8346
```

We can now say things that volume I forbade: "*given the data, the offer almost certainly increases repurchase*" (none of our 200,000 draws gives a negative difference; the normal approximation of the difference gives a probability of error of about $2\times10^{-8}$), and "*the probability that the effect exceeds 5 percentage points is 99.9%, and that it exceeds 10 points, 83%*". To compare with the frequentist approach, the Wald confidence interval for the difference in proportions (volume I, section 3.4.5) is [0.0782, 0.1652], for an observed difference of 0.1217.

```python hide
n1, y1 = counts.loc[1, "customers"], counts.loc[1, "repurchases"]
n0, y0 = counts.loc[0, "customers"], counts.loc[0, "repurchases"]
p1, p0 = y1 / n1, y0 / n0
se = np.sqrt(p1 * (1 - p1) / n1 + p0 * (1 - p0) / n0)
print(f"observed difference     : {p1 - p0:.4f}")
print(f"95% confidence interval : [{p1 - p0 - 1.96 * se:.4f}, {p1 - p0 + 1.96 * se:.4f}]")
```
<!--output-->
```text
observed difference     : 0.1217
95% confidence interval : [0.0782, 0.1652]
```

The two intervals ([0.0778, 0.1647] for credibility, [0.0782, 0.1652] for confidence) are **almost identical** (to the third decimal). This is to be expected: with 1,000 observations per group, the uniform prior weighs almost nothing. But the **interpretation** is profoundly different:

| | Confidence interval (frequentist) | Credible interval (Bayesian) |
|---|---|---|
| What is random | the interval (it changes from one sample to the next) | the parameter $\theta$ (our knowledge) |
| Correct sentence | "the *method* captures the true value in 95% of samples" | "given the data, $\delta$ is in the interval with probability 0.95" |
| Can we say "$P(\delta>0)=\dots$"? | no | **yes** |
| Does it depend on a prior? | no | yes (but the effect fades as $n$ grows) |

> 💡 **What the owner wants to hear.** "The offer is almost certainly useful, and the gain is about 12 percentage points of repurchase (between 8 and 16 with 95% probability)." That is a Bayesian sentence. It is perfectly natural, and in fact most people *intuitively* interpret confidence intervals this way (wrongly, as we saw in volume I, section 3.3.2).

### 6.1.5 Credible interval: equal-tailed or HPD?

There are several ways to build an interval containing 95% of the posterior probability. The two main ones are:

- the **equal-tailed** interval: it leaves 2.5% of the probability on each side (this is what `ppf([0.025, 0.975])` does);
- the **highest posterior density** (HPD) interval: the **shortest** interval with 95% probability. All its points have a higher density than those outside it.

For a symmetric distribution, they coincide. For a skewed distribution (close to 0 or 1, for example), they differ. Take a new channel tried on 20 customers, only one of whom bought again: the posterior is $\mathrm{Beta}(2,20)$, with mean 0.0909. The equal-tailed interval is [0.0117, 0.2382] (width 0.2264); the HPD, obtained by sliding a window of 95% probability along the distribution and keeping the narrowest one, is [0.0026, 0.2080] (width 0.2054).

```python hide
def hpd(dist, mass=0.95, steps=2000):
    """Shortest interval of probability `mass`: slide a window of quantiles."""
    low = np.linspace(0, 1 - mass, steps)
    widths = dist.ppf(low + mass) - dist.ppf(low)
    i = widths.argmin()
    return dist.ppf(low[i]), dist.ppf(low[i] + mass)

# A skewed case: a new channel tried on 20 customers, only 1 repurchase
skewed = stats.beta(1 + 1, 1 + 19)
print("Beta(2, 20)  mean:", round(skewed.mean(), 4))
print("equal-tailed: [%.4f, %.4f]  width %.4f" % (*skewed.ppf([0.025, 0.975]), np.diff(skewed.ppf([0.025, 0.975]))[0]))
h = hpd(skewed)
print("HPD         : [%.4f, %.4f]  width %.4f" % (*h, h[1] - h[0]))
```
<!--output-->
```text
Beta(2, 20)  mean: 0.0909
equal-tailed: [0.0117, 0.2382]  width 0.2264
HPD         : [0.0026, 0.2080]  width 0.2054
```

So the HPD is shorter and closer to zero, which better matches the intuitive idea of an interval that "follows" the density. For the roughly symmetric distributions of this chapter, the difference is minor; the equal-tailed interval is the most common.

### 6.1.6 Choosing the prior: freedom, responsibility and sensitivity

This is the great criticism leveled at the method: "*the prior is subjective*". Let us see in concrete terms what it changes.

**Four priors for a repurchase probability $\theta$.**

| Prior | Parameters | What it says | Weight $a+b$ |
|---|---|---|---|
| Uniform | $\mathrm{Beta}(1,1)$ | "I have no idea" | 2 |
| Jeffreys | $\mathrm{Beta}(\tfrac12,\tfrac12)$ | invariant under reparametrization (more weight at the edges) | 1 |
| Realistic informative | $\mathrm{Beta}(20,20)$ | "in my experience, around 50%, give or take several points" | 40 |
| **Wrong** informative | $\mathrm{Beta}(2,18)$ | "I am sure that very few customers buy again" (≈ 10%) | 20 |

Let us compare the posteriors as the data become more and more plentiful: the first **10** customers with the offer (3 repurchases), then the first **100** (55 repurchases), then all **1,015** (578 repurchases). Here are the posterior mean and the 95% credible interval:

| $n$ | Uniform Beta(1,1) | Jeffreys Beta(½,½) | Informative Beta(20,20) | Wrong informative Beta(2,18) |
|---:|---|---|---|---|
| 10 | 0.333 [0.109, 0.610] | 0.318 [0.093, 0.606] | 0.460 [0.325, 0.598] | **0.167** [0.058, 0.317] |
| 100 | 0.549 [0.452, 0.644] | 0.550 [0.452, 0.645] | 0.536 [0.453, 0.617] | 0.475 [0.387, 0.564] |
| 1,015 | 0.569 [0.539, 0.600] | 0.569 [0.539, 0.600] | 0.567 [0.537, 0.597] | 0.560 [0.530, 0.590] |

The observed frequencies are 0.30, 0.55 and 0.569 respectively.

```python hide
with_offer = customers.loc[customers["welcome_offer"] == 1, "repurchase_12m"].to_numpy()
priors = {"Uniform Beta(1,1)": (1, 1), "Jeffreys Beta(.5,.5)": (0.5, 0.5),
          "Informative Beta(20,20)": (20, 20), "Wrong informative Beta(2,18)": (2, 18)}

rows = []
for n in (10, 100, len(with_offer)):
    y = with_offer[:n].sum()
    for name, (a, b) in priors.items():
        dist = stats.beta(a + y, b + n - y)
        low, high = dist.ppf([0.025, 0.975])
        rows.append({"n": n, "repurchases": int(y), "prior": name,
                     "posterior mean": round(dist.mean(), 3),
                     "95% low": round(low, 3), "95% high": round(high, 3)})
sensitivity = pd.DataFrame(rows)
print(sensitivity.to_string(index=False))
print("\nobserved frequency over the first 10:", with_offer[:10].mean(), "| over 100:", with_offer[:100].mean(),
      "| over", len(with_offer), ":", round(with_offer.mean(), 3))
```
<!--output-->
```text
   n  repurchases                        prior  posterior mean  95% low  95% high
  10            3            Uniform Beta(1,1)           0.333    0.109     0.610
  10            3         Jeffreys Beta(.5,.5)           0.318    0.093     0.606
  10            3      Informative Beta(20,20)           0.460    0.325     0.598
  10            3 Wrong informative Beta(2,18)           0.167    0.058     0.317
 100           55            Uniform Beta(1,1)           0.549    0.452     0.644
 100           55         Jeffreys Beta(.5,.5)           0.550    0.452     0.645
 100           55      Informative Beta(20,20)           0.536    0.453     0.617
 100           55 Wrong informative Beta(2,18)           0.475    0.387     0.564
1015          578            Uniform Beta(1,1)           0.569    0.539     0.600
1015          578         Jeffreys Beta(.5,.5)           0.569    0.539     0.600
1015          578      Informative Beta(20,20)           0.567    0.537     0.597
1015          578 Wrong informative Beta(2,18)           0.560    0.530     0.590

observed frequency over the first 10: 0.3 | over 100: 0.55 | over 1015 : 0.569
```

Let us read this table block by block:

- **$n=10$**: the priors matter *a lot*. The posterior means range from 0.167 to 0.460, and the "wrong" prior (which believes in 10%) pulls the mean strongly downward.
- **$n=100$**: the gaps narrow, but the wrong prior still weighs in.
- **$n=1{,}015$**: the four posterior means are **practically equal** (within one percentage point: 0.560 to 0.569), even that of the wrong prior. The prior has been "forgotten".

> 🧪 **It is a theorem, not just an observation.** When $n\to\infty$, as long as the prior does not give zero probability to the neighborhood of the true value of $\theta$, the posterior concentrates around the true value, and its shape becomes that of a normal distribution (the Bernstein-von Mises theorem). In other words: **with enough data, people with different priors end up agreeing**. This is the strongest argument in favor of the method. The strongest argument against it: with *few* data, the conclusion depends on the prior, and then you must **say so**.

> ⚠️ **Three rules of good hygiene.**
> 1. **Always say which prior you used**, and justify it in one sentence.
> 2. **Run a sensitivity analysis**: redo the calculation with two or three reasonable priors. If the conclusion does not change, so much the better; if it does, that is important information for the reader ("our data are not sufficient to decide").
> 3. **Never put zero probability** on a possible value: no data could ever bring it back (this is "Cromwell's rule": "*I beseech you, think it possible that you may be mistaken*").

**"Weakly informative" priors.** In practice, neither the completely uniform prior nor the very precise one is ideal. We often prefer distributions that are wide but **rule out the absurd**: for example, for a logistic regression coefficient, a normal distribution centered at 0 with a standard deviation of 1.5 or 2.5 rules out odds ratios of $e^{10}$ while letting through all plausible values. We will use such priors in 6.3, and we will see in 6.4.3 how to *check* that a prior is reasonable.

### 6.1.7 Credible interval versus confidence interval: an experiment

Is a 95% credible interval "good" in the frequentist sense? Let us run the experiment: fix a true value $\theta$, simulate 20,000 samples of size $n=30$, and count how often each interval contains $\theta$ (its **coverage**). We compare the Wald interval (volume I, section 3.3.4), the Wilson interval and the equal-tailed $\mathrm{Beta}(1,1)$ credible interval. Here is the coverage obtained (the target is 0.95):

| true $\theta$ | Wald | Wilson | credible |
|---:|---:|---:|---:|
| 0.05 | 0.781 | 0.940 | 0.940 |
| 0.10 | 0.806 | 0.974 | 0.974 |
| 0.30 | 0.954 | 0.930 | 0.930 |
| 0.50 | 0.958 | 0.958 | 0.958 |

```python hide
from statsmodels.stats.proportion import proportion_confint

def coverage(true_theta, n=30, reps=20_000, seed=62):
    rng = np.random.default_rng(seed)
    y = rng.binomial(n, true_theta, reps)
    res = {}
    for method in ("normal", "wilson"):
        low, high = proportion_confint(y, n, alpha=0.05, method=method)
        res[method] = np.mean((low <= true_theta) & (true_theta <= high))
    dist = stats.beta(1 + y, 1 + n - y)
    low, high = dist.ppf(0.025), dist.ppf(0.975)
    res["credible Beta(1,1)"] = np.mean((low <= true_theta) & (true_theta <= high))
    return res

rows = []
for th in (0.05, 0.10, 0.30, 0.50):
    r = coverage(th)
    rows.append({"true θ": th, "Wald": round(r["normal"], 3), "Wilson": round(r["wilson"], 3),
                 "credible": round(r["credible Beta(1,1)"], 3)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
 true θ  Wald  Wilson  credible
   0.05 0.781   0.940     0.940
   0.10 0.806   0.974     0.974
   0.30 0.954   0.930     0.930
   0.50 0.958   0.958     0.958
```

For $\theta$ close to 0 (5% or 10%), the Wald interval falls far below 95%: it covers the true value in only 78% to 81% of cases (the known flaw we pointed out in volume I). The credible interval with a uniform prior, on the other hand, stays between 93% and 97%, which is far from obvious: *it was built without any concern for coverage*. Notice too that its coverage is **identical** to that of the Wilson interval in all four rows. This is no accident: for $n=30$ the bounds of the two intervals differ by about 0.002 at most, and for these four values of $\theta$ they reach the same decision for every possible number of successes. The Bayesian approach and the best frequentist interval meet. This is a general result: under mild assumptions, the credible intervals of regular models have good frequentist coverage when $n$ is large enough.

### 6.1.8 Other conjugate pairs: Poisson-Gamma and Normal-Normal

The idea of conjugacy goes beyond the Beta-binomial case. Here are two other very useful pairs; their proofs have **exactly the same structure** (multiply, recognize a shape, normalize).

**Poisson-Gamma (counts).** We observe independent counts $y_1,\dots,y_n$ with distribution $\mathrm{Poisson}(\lambda)$, where $\lambda\sim\mathrm{Gamma}(a,\text{rate }b)$ has density $\propto\lambda^{a-1}e^{-b\lambda}$.

> 📐 **Theorem.** $\lambda\mid y\;\sim\;\mathrm{Gamma}\!\left(a+\sum_i y_i,\;\; b+n\right)$.
>
> *Proof.* $p(y\mid\lambda)\propto\prod_i\lambda^{y_i}e^{-\lambda}=\lambda^{\sum y_i}e^{-n\lambda}$. Multiplying by the prior: $p(\lambda\mid y)\propto\lambda^{a+\sum y_i-1}e^{-(b+n)\lambda}$, which is the density of a $\mathrm{Gamma}(a+\sum y_i,\,b+n)$. $\square$

*Worked by hand.* Five weeks: 3, 5, 4, 6, 2 orders on the website. Prior $\mathrm{Gamma}(a=2,\ b=0.5)$ (mean $a/b=4$ orders per week, very vague). $\sum y_i=20$, $n=5$: posterior $\mathrm{Gamma}(22,\ 5.5)$, with mean $22/5.5=4$. (A coincidence: the prior and the data agreed on 4.)

Let us apply this to the **customers acquired through the Shop channel**: their number of orders per year (`orders_per_year`), modeled by $\mathrm{Poisson}(\lambda)$ with the same $\lambda$ for everyone. There are 504 of them, with 2,085 orders in total (mean 4.137). With the prior $\mathrm{Gamma}(2,\,0.5)$ (mean 4, very vague), the posterior is $\mathrm{Gamma}(2{,}087,\ 504.5)$, with mean 4.137 and 95% credible interval [3.961, 4.316].

```python hide
shop = customers.loc[customers["acquisition_channel"] == "Shop", "orders_per_year"].to_numpy()
n_s, sum_s = len(shop), shop.sum()
a0, b0 = 2.0, 0.5                                   # prior Gamma(2, rate 0.5): mean 4, very vague
post_lam = stats.gamma(a=a0 + sum_s, scale=1 / (b0 + n_s))
print(f"Shop customers: n = {n_s}, total orders = {sum_s}, mean = {shop.mean():.3f}")
print(f"posterior Gamma({a0 + sum_s:.0f}, rate {b0 + n_s:.1f}): mean {post_lam.mean():.3f}, "
      f"95% interval [{post_lam.ppf(0.025):.3f}, {post_lam.ppf(0.975):.3f}]")
print(f"observed variance / observed mean = {shop.var(ddof=1) / shop.mean():.2f}   (would be 1 for a true Poisson distribution)")
```
<!--output-->
```text
Shop customers: n = 504, total orders = 2085, mean = 4.137
posterior Gamma(2087, rate 504.5): mean 4.137, 95% interval [3.961, 4.316]
observed variance / observed mean = 3.32   (would be 1 for a true Poisson distribution)
```

The interval is narrow: we are "sure" of $\lambda$ to within about 0.18. But let us look at the spread: for a true Poisson distribution, the variance and the mean are equal (volume I, section 2.2); here the variance/mean ratio is 3.32, **more than three times** the expected value. The customers are *heterogeneous* (some order a lot, others little), and the Poisson model, which assumes the same $\lambda$ for everyone, is **wrong**. The interval is therefore too narrow, **and the Bayesian calculation did not tell us so**. It never does on its own: a posterior is always *conditional on the model being valid*. We will see in 6.4.2 how to check a model and how to repair one (this is also the subject of section 2.3.3 on overdispersion).

> ⚠️ **The most common pitfall in Bayesian modeling.** A very narrow posterior does **not** prove that we can be sure: it proves that we can be sure *if the model is right*. A wrong model produces intervals that are narrow and wrong, just as elegantly.

**Normal-Normal (mean of a normal distribution, known variance).** If $y_i\sim\mathcal N(\mu,\sigma^2)$ with $\sigma$ known and $\mu\sim\mathcal N(\mu_0,\tau_0^2)$, then $\mu\mid y\sim\mathcal N(\mu_n,\tau_n^2)$ with
$$\frac1{\tau_n^2}=\frac1{\tau_0^2}+\frac n{\sigma^2},\qquad \mu_n=\tau_n^2\left(\frac{\mu_0}{\tau_0^2}+\frac{n\bar y}{\sigma^2}\right).$$
We add **precisions** (the inverses of the variances) and take an average **weighted by the precisions**.

> 📐 **Proof.** Write the logarithms: $\log p(\mu\mid y)=\text{const}-\frac{(\mu-\mu_0)^2}{2\tau_0^2}-\frac{\sum(y_i-\mu)^2}{2\sigma^2}$. Now $\sum(y_i-\mu)^2=\sum(y_i-\bar y)^2+n(\bar y-\mu)^2$, and the first term does not depend on $\mu$. What remains is a quadratic polynomial in $\mu$:
> $$-\tfrac12\left[\mu^2\left(\tfrac1{\tau_0^2}+\tfrac n{\sigma^2}\right)-2\mu\left(\tfrac{\mu_0}{\tau_0^2}+\tfrac{n\bar y}{\sigma^2}\right)\right]+\text{const}.$$
> A quadratic polynomial in $\mu$ inside the exponential is a normal density; by "completing the square", we read off its precision $\frac1{\tau_n^2}$ (the coefficient of $\mu^2$) and its mean $\mu_n$ (the ratio of the coefficient of $\mu$ to that of $\mu^2$). $\square$

*Worked by hand.* We are interested in $\mu$ = the mean of the logarithm of a customer's average order value. Suppose $\sigma=0.35$ is known (a convenient assumption, which we will drop in 6.3), with a prior $\mathcal N(4.0,\ 0.5^2)$ and $n=5$ customers whose mean is $\bar y=4.4$. The precisions are $1/0.5^2=4$ for the prior and $5/0.35^2=40.82$ for the data. Total precision: $44.82$, so $\tau_n=1/\sqrt{44.82}=0.149$. Mean: $\mu_n=\dfrac{4\times4.0+40.82\times4.4}{44.82}=\dfrac{16+179.6}{44.82}=4.364$. The data (91% of the weight) win easily.

For the 449 buyers of the Shop channel, the mean of the log order value is 4.2183; under the same assumptions, the posterior of $\mu$ is $\mathcal N(4.2181,\ 0.0165^2)$, with 95% interval [4.1857, 4.2504].

```python hide
# Check the hand calculation, then apply it to the 449 buyers of the Shop channel
def normal_normal(mu0, tau0, sigma, ybar, n):
    prec = 1 / tau0**2 + n / sigma**2
    return (mu0 / tau0**2 + n * ybar / sigma**2) / prec, 1 / np.sqrt(prec)

mu_n, tau_n = normal_normal(4.0, 0.5, 0.35, 4.4, 5)
print(f"worked by hand: mu_n = {mu_n:.3f}, tau_n = {tau_n:.3f}   (weight of the data: {(5 / 0.35**2) / (1 / 0.5**2 + 5 / 0.35**2):.3f})")

buyers = customers[(customers["acquisition_channel"] == "Shop") & (customers["average_order"] > 0)]
ly = np.log(buyers["average_order"])
mu_n, tau_n = normal_normal(4.0, 0.5, 0.35, ly.mean(), len(ly))
print(f"{len(ly)} Shop buyers: mean of the log order value = {ly.mean():.4f}")
print(f"posterior of mu: N({mu_n:.4f}, {tau_n:.4f}²) | 95% interval [{mu_n - 1.96 * tau_n:.4f}, {mu_n + 1.96 * tau_n:.4f}]")
print(f"i.e. a 'typical' (median) order value of ${np.exp(mu_n):.1f}, 95% interval [${np.exp(mu_n - 1.96 * tau_n):.1f}, ${np.exp(mu_n + 1.96 * tau_n):.1f}]")
```
<!--output-->
```text
worked by hand: mu_n = 4.364, tau_n = 0.149   (weight of the data: 0.911)
449 Shop buyers: mean of the log order value = 4.2183
posterior of mu: N(4.2181, 0.0165²) | 95% interval [4.1857, 4.2504]
i.e. a 'typical' (median) order value of $67.9, 95% interval [$65.7, $70.1]
```

The "typical" order value (the median, since $\mu$ lives on the log scale) of a Shop buyer is about \$67.9, with a 95% interval of [\$65.7, \$70.1]. Since the data are simulated, we know the truth: the generator was programmed with a mean log order value of $4.00+0.22=4.22$ for the Shop, that is, $e^{4.22}\approx68.0$ dollars. The credible interval does contain this value.

### 6.1.9 The predictive distribution: predicting something new

An estimate of $\theta$ is not an end in itself. The owner wants **predictions**: "*of the next 100 customers with the offer, how many will buy again?*" There are two ways to answer:

- **Plug-in**: replace $\theta$ by its estimate $\hat\theta=0.5695$ and use $\mathrm{Bin}(100,\hat\theta)$. This **ignores** the uncertainty about $\theta$.
- **Posterior predictive**: **average** the binomial distribution over all plausible values of $\theta$, weighted by their posterior probability:
$$p(\tilde y\mid y)=\int p(\tilde y\mid\theta)\,p(\theta\mid y)\,d\theta.$$
For a Beta posterior, this integral is known: it is the **Beta-binomial** distribution. For 100 new customers with the offer, we get:

| Method | Mean | Standard deviation | 95% interval |
|---|---:|---:|---|
| plug-in $\mathrm{Bin}(100,\hat\theta)$ | 56.95 | 4.95 | [47, 67] |
| Beta-binomial predictive | 56.93 | 5.19 | [47, 67] |
| simulation ($\theta$, then $y$) | 56.94 | 5.20 | [47, 67] |

```python hide
post1 = post[1]
n_new = 100
plug = stats.binom(n_new, with_offer.mean())
pred = stats.betabinom(n_new, post1.args[0], post1.args[1])

for name, dist in (("plug-in  Bin(100, θ̂)", plug), ("Beta-binomial predictive", pred)):
    print(f"{name:28s} mean {dist.mean():6.2f} | standard deviation {dist.std():5.2f} | "
          f"95% interval [{dist.ppf(0.025):.0f}, {dist.ppf(0.975):.0f}]")

# The same thing by simulation: draw θ from the posterior, then y from Bin(100, θ)
rng = np.random.default_rng(63)
theta_s = post1.rvs(100_000, random_state=rng)
y_s = rng.binomial(n_new, theta_s)
print(f"simulation: mean {y_s.mean():.2f}, standard deviation {y_s.std():.2f}, "
      f"95% interval [{np.percentile(y_s, 2.5):.0f}, {np.percentile(y_s, 97.5):.0f}]")
```
<!--output-->
```text
plug-in  Bin(100, θ̂)        mean  56.95 | standard deviation  4.95 | 95% interval [47, 67]
Beta-binomial predictive     mean  56.93 | standard deviation  5.19 | 95% interval [47, 67]
simulation: mean 56.94, standard deviation 5.20, 95% interval [47, 67]
```

The predictive distribution is **slightly wider** than the plug-in one (standard deviation 5.19 versus 4.95): to the variability of the binomial draw it adds the uncertainty about $\theta$. The 95% intervals are identical here ([47, 67]) because, with 1,015 customers in the sample, the uncertainty about $\theta$ is small; with 10 customers, the gap would be huge. The simulation (draw $\theta$, then $y$) recovers the exact distribution: 56.94 versus 56.93 for the mean. Remember the principle, because it is general: **an honest prediction includes the uncertainty about the parameters**. This is a natural advantage of the Bayesian approach: the predictive distribution comes at no extra effort, simply by simulating (*simulate $\theta$, then simulate the data given $\theta$*). We will do this systematically to check models in 6.4.

> ✅ **Key takeaways (6.1).**
> - Posterior $\propto$ likelihood $\times$ prior. The likelihood is the one from volume I.
> - **Conjugate distributions** (Beta-binomial, Gamma-Poisson, Normal-Normal) give the posterior **exactly**, by simply adding parameters or precisions.
> - A **credible interval** allows the sentence "$\theta$ is in the interval with probability 95%"; numerically, it coincides with the confidence interval when the prior is flat and the data are plentiful.
> - The prior matters a lot with few data and hardly at all with many. **State it, justify it, try several.**
> - A narrow posterior is only valid if the **model** is right (see the Poisson model above).
> - The **predictive** distribution includes the uncertainty about the parameters.
> - When the posterior is not a known distribution (logistic regression, hierarchical models…), we have to **simulate**: that is the subject of sections 6.2 and 6.3.

> 📒 **Practice.** Workbook, chapter 6: application 6.1, exercises 6.1 to 6.4.
