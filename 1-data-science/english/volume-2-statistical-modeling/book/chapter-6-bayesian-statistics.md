# Chapter 6: Bayesian Statistics and Simulation

> "All knowledge is a belief that we have promised to revise in the light of the facts."

In volume I, we measured uncertainty with **confidence intervals** and **p-values**. This way of working, called *frequentist*, answers the question: "*if I repeated my study thousands of times, how often would my method make this or that error?*" It is a rigorous answer… but it is not the one the owner is waiting for. The owner asks instead: "*given what I have observed, what is the probability that the welcome offer works?*" That is a **probability about the parameter itself**.

**Bayesian** statistics answers this question directly, by applying Bayes' theorem (volume I, section 2.1) no longer to events, but to **unknown parameters**. It adds an ingredient that frequentism refuses: **what we know before looking at the data** (the *prior* distribution). In return, it often requires integrals that nobody can compute by hand. This is where **simulation** (Monte Carlo, MCMC) comes in, and it has become the central tool of modern modeling, Bayesian or not.

## The path through this chapter

- **6.1 Bayesian inference and priors**: Bayes' theorem for a parameter, examples worked by hand, conjugate distributions, the choice of the prior, the predictive distribution.
- **6.2 Monte Carlo methods**: estimate an expected value or a probability by **simulating**, convergence at rate $1/\sqrt n$, importance sampling, variance reduction.
- **6.3 MCMC**: when we cannot simulate directly, we build a **Markov chain** whose limiting distribution is the one we want. Metropolis-Hastings and Gibbs, whose cores fit in a few lines of NumPy.
- **6.4 Checking Bayesian models**: find out whether the chain has converged, whether the model is plausible, and how to compare two models.
- ➕ **Going further**: **extreme value** theory (6.5) and **copulas** (6.6), which model rare events and dependence.

> 🧭 **How to read this chapter.** Sections 6.1 and 6.2 are almost independent of each other (only 6.2.3 reuses the result of 6.1.4) and each reads well in one sitting. Section 6.3 assumes 6.1 (for the meaning of the *posterior* distribution) and 6.2 (for the meaning of "simulated sample"). Section 6.4 assumes 6.3. The ➕ sections 6.5 and 6.6 only require chapter 2 of volume I (and, for simulation by inversion, section 6.2.4); they can be read on their own.

> 📦 **The data we use.** Mainly `data/customers.csv` (2,000 customers of the shop, simulated; see the introduction to this volume). We are interested above all in `repurchase_12m` (did the customer order again within 12 months?), `welcome_offer` (an offer given **at random** to half of the customers), `acquisition_channel` and `orders_per_year`. Since the data are **simulated**, we will know the true value of several parameters at the end: a good opportunity to check that the method recovers them.

> ⚠️ **Honesty about the tools.** The professional Bayesian libraries (PyMC, Stan) **are not installed** in the environment used to produce this book. Their code is shown in section 6.3.7, marked "not run". All the algorithms whose results we report are **written by hand in NumPy**: it is also the best way to understand what these libraries do for you.

> 📒 **The code and the exercises.** In this book, code appears only when the algorithm is the subject (the Metropolis walk, the Gibbs sampler, the log-posterior). Yet all the simulations, all the charts and all the figures quoted are produced by code that was actually run, with fixed seeds. The **Exercises and Applications Workbook** (chapter 6) gives this code step by step, with six guided applications and fourteen solved exercises. Since the seeds are fixed, you will find the same numbers, apart from very small variations between library versions.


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


![With 7 repurchases out of 10: the flat prior (gray dashes); the normalized likelihood (thick orange) and the posterior Beta(8, 4) (blue), which are superimposed; with an informative Beta(5, 5) prior, the posterior Beta(12, 8) (violet, dash-dotted) is pulled toward 0.5.](figures/ch06-bayes-10-customers.png)

The largest gap between the grid and the exact distribution is zero to the precision shown (and the exact mean is indeed $8/12=0.6667$): the eleven-point grid was not so bad. Notice, in the plot, that the *posterior* and the normalized likelihood are **exactly superimposed**: with a flat prior, **the data speak for themselves** (the formula makes it obvious: multiplying by a constant does not change the shape). With an informative $\mathrm{Beta}(5,5)$ prior (that of someone who already believes in a rate close to 50%), the posterior $\mathrm{Beta}(12,8)$ has mean $12/20=0.60$: it is **pulled toward 0.5**, which is the compromise in the formula above.

> ✅ **Key takeaways (6.1.1 to 6.1.3).** Posterior $\propto$ likelihood $\times$ prior. With a Beta prior and binomial data, the posterior is a Beta whose parameters are obtained by **adding the observed successes and failures**. The posterior mean is a compromise between prior and data, in which the prior weighs less and less as data accumulate.

### 6.1.4 Comparing two groups: the distribution of the difference

Let us move on to the 2,000 customers. The welcome offer was given **at random** to half of them, so comparing the two groups is a genuine experiment (we will come back to this in chapter ➕ 7). Without the offer, 441 of the 985 customers bought again (44.77%); with the offer, 578 of the 1,015 (56.95%).


With a $\mathrm{Beta}(1,1)$ prior for each group, the two posteriors are $\mathrm{Beta}(1+y,\,1+n-y)$, that is:

| Group | Posterior | Mean | 95% credible interval |
|---|---|---:|---|
| without offer | $\mathrm{Beta}(442,\,545)$ | 0.4478 | [0.4169, 0.4789] |
| with offer | $\mathrm{Beta}(579,\,438)$ | 0.5693 | [0.5388, 0.5996] |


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


For $\theta$ close to 0 (5% or 10%), the Wald interval falls far below 95%: it covers the true value in only 78% to 81% of cases (the known flaw we pointed out in volume I). The credible interval with a uniform prior, on the other hand, stays between 93% and 97%, which is far from obvious: *it was built without any concern for coverage*. Notice too that its coverage is **identical** to that of the Wilson interval in all four rows. This is no accident: for $n=30$ the bounds of the two intervals differ by about 0.002 at most, and for these four values of $\theta$ they reach the same decision for every possible number of successes. The Bayesian approach and the best frequentist interval meet. This is a general result: under mild assumptions, the credible intervals of regular models have good frequentist coverage when $n$ is large enough.

### 6.1.8 Other conjugate pairs: Poisson-Gamma and Normal-Normal

The idea of conjugacy goes beyond the Beta-binomial case. Here are two other very useful pairs; their proofs have **exactly the same structure** (multiply, recognize a shape, normalize).

**Poisson-Gamma (counts).** We observe independent counts $y_1,\dots,y_n$ with distribution $\mathrm{Poisson}(\lambda)$, where $\lambda\sim\mathrm{Gamma}(a,\text{rate }b)$ has density $\propto\lambda^{a-1}e^{-b\lambda}$.

> 📐 **Theorem.** $\lambda\mid y\;\sim\;\mathrm{Gamma}\!\left(a+\sum_i y_i,\;\; b+n\right)$.
>
> *Proof.* $p(y\mid\lambda)\propto\prod_i\lambda^{y_i}e^{-\lambda}=\lambda^{\sum y_i}e^{-n\lambda}$. Multiplying by the prior: $p(\lambda\mid y)\propto\lambda^{a+\sum y_i-1}e^{-(b+n)\lambda}$, which is the density of a $\mathrm{Gamma}(a+\sum y_i,\,b+n)$. $\square$

*Worked by hand.* Five weeks: 3, 5, 4, 6, 2 orders on the website. Prior $\mathrm{Gamma}(a=2,\ b=0.5)$ (mean $a/b=4$ orders per week, very vague). $\sum y_i=20$, $n=5$: posterior $\mathrm{Gamma}(22,\ 5.5)$, with mean $22/5.5=4$. (A coincidence: the prior and the data agreed on 4.)

Let us apply this to the **customers acquired through the Shop channel**: their number of orders per year (`orders_per_year`), modeled by $\mathrm{Poisson}(\lambda)$ with the same $\lambda$ for everyone. There are 504 of them, with 2,085 orders in total (mean 4.137). With the prior $\mathrm{Gamma}(2,\,0.5)$ (mean 4, very vague), the posterior is $\mathrm{Gamma}(2{,}087,\ 504.5)$, with mean 4.137 and 95% credible interval [3.961, 4.316].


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


## 6.2 Monte Carlo methods

> 💡 **Intuition.** How can we find the probability of rolling a "double six" with two dice? We can reason ($1/36$). Or else… **roll the dice** ten thousand times and count. The second method is less elegant, but it has one priceless quality: it **also** works when reasoning is impossible. Not everyone can calculate the probability that a portfolio loses more than 10%, or the probability that a complicated *posterior* exceeds a threshold. But everyone can **simulate** and count. The name comes from the Monte Carlo casino, where chance is the business. The method was developed at Los Alamos in the 1940s.

### 6.2.1 The principle: compute an expected value by averaging simulations

Almost everything we want to compute in probability and statistics is an **expected value**:
- a probability is the expected value of an indicator: $P(X\in A)=\mathbb E[\mathbf 1_{A}(X)]$;
- an integral $\int g(x)f(x)\,dx$ is the expected value $\mathbb E[g(X)]$ for $X$ with density $f$;
- a posterior mean, a risk, a price, a probability of ruin…

The law of large numbers (volume I, section 2.4) says that the sample mean converges to the expected value. Hence the idea:

> **Monte Carlo estimator.** To estimate $\theta=\mathbb E[g(X)]$, simulate independent $X_1,\dots,X_n$ with the same distribution as $X$, and take
> $$\hat\theta_n=\frac1n\sum_{i=1}^n g(X_i).$$

**Worked by hand: estimating $\pi$ with darts.** We throw darts uniformly into the square $[0,1]^2$. The probability of landing in the quarter disk $x^2+y^2<1$ is its area, $\pi/4$. So $\pi=4\,\mathbb E[\mathbf 1\{X^2+Y^2<1\}]$. Here are ten darts (chosen once and for all); for each one we check by hand whether $x^2+y^2<1$:

| dart | $(x,y)$ | $x^2+y^2$ | inside? |
|---|---|---|---|
| 1 | (0.10, 0.90) | 0.82 | yes |
| 2 | (0.80, 0.70) | 1.13 | no |
| 3 | (0.35, 0.20) | 0.1625 | yes |
| 4 | (0.95, 0.30) | 0.9925 | yes |
| 5 | (0.60, 0.55) | 0.6625 | yes |
| 6 | (0.05, 0.15) | 0.025 | yes |
| 7 | (0.90, 0.90) | 1.62 | no |
| 8 | (0.45, 0.85) | 0.925 | yes |
| 9 | (0.70, 0.10) | 0.50 | yes |
| 10 | (0.25, 0.65) | 0.485 | yes |

Eight darts out of ten are inside: $\hat\pi=4\times0.8=3.2$. Not very precise, but the idea is there. Now let the computer throw a million darts. The Monte Carlo estimator fits in three lines:

```python
rng = np.random.default_rng(640)
xy = rng.random((1_000_000, 2))                        # a million darts in the square
print(4 * ((xy**2).sum(axis=1) < 1).mean())            # 4 times the proportion in the quarter disk
```
<!--output-->
```text
3.140556
```
With a million darts, we find $3.1406$: the error is about one thousandth (the exact figure depends on the generator's seed).


As we increase the number of darts $n$, the estimate approaches $\pi$, **without ever being exact**:

| $n$ | estimate | error | theoretical standard deviation of the estimator |
|---:|---:|---:|---:|
| 100 | 3.12000 | −0.02159 | 0.16422 |
| 1,000 | 3.15200 | 0.01041 | 0.05193 |
| 10,000 | 3.13000 | −0.01159 | 0.01642 |
| 100,000 | 3.13760 | −0.00399 | 0.00519 |
| 1,000,000 | 3.14366 | 0.00207 | 0.00164 |

But how fast does the error decrease? That is the next question.

### 6.2.2 The rate of convergence: $1/\sqrt n$

Each term $g(X_i)$ is a random variable with variance $\sigma^2=\mathrm{Var}(g(X))$. The estimator $\hat\theta_n$ is unbiased and, since the $X_i$ are independent (volume I, section 2.3):
$$\mathrm{Var}(\hat\theta_n)=\frac{\sigma^2}{n},\qquad\text{so}\qquad \text{standard error}=\frac{\sigma}{\sqrt n}.$$
The central limit theorem (volume I, section 2.4) adds that, for large $n$, $\hat\theta_n\approx\mathcal N(\theta,\sigma^2/n)$. This gives us a Monte Carlo **confidence interval**, $\hat\theta_n\pm1.96\,\hat\sigma/\sqrt n$, where $\hat\sigma$ is the sample standard deviation of the $g(X_i)$. For $\pi$, $g=4\cdot\mathbf 1\{\dots\}$ is a variable that equals 4 with probability $p=\pi/4$ and 0 otherwise, hence $\sigma^2=16\,p(1-p)=\pi(4-\pi)$: this is the theoretical value in the table above.

**Practical consequence.** To **divide the error by 10**, we need **100 times more simulations**. One more decimal of precision costs 100 times more computation. That is slow. Let us check it with an experiment: for each $n$, we repeat the estimation of $\pi$ 300 times and measure the observed standard deviation of the estimates. The result:

| $n$ | observed standard deviation | theory $\sigma/\sqrt n$ |
|---:|---:|---:|
| 100 | 0.16832 | 0.16422 |
| 1,000 | 0.05164 | 0.05193 |
| 10,000 | 0.01591 | 0.01642 |
| 100,000 | 0.00503 | 0.00519 |


The slope of $\log(\text{standard deviation})$ against $\log n$ is $-0.508$, almost exactly $-1/2$: gaining two decimals costs a factor of $10^4$ in simulations.


![Left: 1,000 darts in the square, blue if they land in the quarter disk, orange otherwise. Right: the standard deviation of the estimator of π against the number of simulations, on logarithmic scales; it follows the line of slope −1/2.](figures/ch06-monte-carlo-pi.png)

> 💡 **Why use such a slow method?** In dimension 1, a deterministic method (the rectangles of volume I, section 1.2) is far more efficient: the error of the trapezoidal rule decreases like $1/n^2$. But the $1/\sqrt n$ rate of Monte Carlo has an extraordinary property: **it does not depend on the dimension**. A grid of 10 points per axis requires $10^{d}$ evaluations in dimension $d$; Monte Carlo keeps the same pace. An illustration: the volume of the unit ball in dimension 10, whose exact value is $\pi^{5}/5!\approx2.5502$. We draw a million points in the cube $[-1,1]^{10}$ (of volume $2^{10}$) and count those that land in the ball: the estimate is $2.602\pm0.101$ (95% interval), compatible with the exact value. A grid of 10 points per axis would have required ten billion evaluations.


> ⚠️ **The other side of the coin.** Notice that only a tiny fraction of the points lands in the ball in dimension 10 (2,541 out of a million, or 0.25%): the cube is "almost empty of ball". This inefficiency gets worse as the dimension grows. Sections 6.2.5 (importance sampling) and 6.3 (MCMC) are the answers to this problem: put the points **where they matter**.

### 6.2.3 Carrying all the uncertainty through to a decision

In 6.1.4, we showed that the welcome offer raises the repurchase probability by about 12 points. But it **costs** something: the discount granted. Should it be offered to all future customers?

Let us set the assumptions of the study (invented for the exercise, to be replaced by the shop's real values):
- the owner's margin is **30%** of the order value;
- the offer costs **\$1.50 per customer** (the discount, whoever the customer is);
- a customer who buys again generates an order value drawn at random from those of the observed buyers (the empirical distribution, which is our best picture of the distribution of order values).

The net gain **per customer** of the policy "send the offer" is therefore
$$G=(\theta_1-\theta_0)\times m-c,\qquad m=0.30\times\text{average order value of a buyer},\quad c=1.50.$$
The unknowns are $\theta_1,\theta_0$ (we have their posteriors, 6.1.4) and $m$ (we "simulate" it by resampling the observed order values, which is a bootstrap). Monte Carlo lets us carry **all** the uncertainty through to the result, which no simple formula would do. In practice, we build 100,000 "scenarios": in each one, we draw $\theta_1$ and $\theta_0$ from their posteriors, draw an average margin $m$ by resampling the order values, and compute $G$. The distribution of the $G$ values is the answer. The average margin is \$18.37 per repurchase (average order value of buyers: \$61.23).


The calculation gives a mean net gain of \$0.731 per customer (90% interval: [\$0.062, \$1.400]), a probability of 0.964 that the offer is profitable and, for 5,000 new customers, an expected gain of \$3,656 (more than \$312 in 95% of the scenarios). This is the kind of answer a decision-maker is really waiting for: not "the effect is significant" but "*the offer is very probably profitable (about a 96% chance), the expected gain is \$0.73 per customer, or \$3,700 for 5,000 customers, and in 95% of the scenarios we gain at least \$300*". Notice that the gain per customer remains **modest** and that the 90% interval ([\$0.06, \$1.40]) comes close to zero: the offer is no gold mine, and a cost of \$2 (instead of \$1.50) would make it doubtful. Since the cost and margin figures are invented, the right practice is to redo the calculation for several values. Observe too that **all** the sources of uncertainty (the two rates, the margin) are carried through in one go, simply by simulating them together.

> 🧪 **A point of rigor.** The calculation assumes that the effect of the offer on repurchase translates, for each extra customer who buys again, into an "average" order value. In the simulated data, the offer acts on the *probability* of repurchase (this is true by construction); a real study would also check whether the customers "nudged" by the offer spend as much as the others. A model only answers the question it was asked.

### 6.2.4 Making draws: inversion and rejection

So far, we have used `rng.random`, `stats.beta.rvs` and so on as black boxes. How does a computer produce a draw from a given distribution? Here are the two basic methods, which also explain why complicated *posteriors* are a problem.

**Method 1: inversion.** We start from a uniform distribution $U\sim\mathcal U(0,1)$, which the computer knows how to produce.

> 📐 **Theorem (inversion).** Let $F$ be a continuous, strictly increasing cumulative distribution function, with inverse $F^{-1}$. Then $X=F^{-1}(U)$ has cumulative distribution function $F$.
>
> *Proof.* For all $x$, $P(X\le x)=P(F^{-1}(U)\le x)=P(U\le F(x))=F(x)$, because $F$ is increasing and $P(U\le u)=u$ for $u\in[0,1]$. $\square$

*Example.* The waiting time for a parcel follows an exponential distribution with mean 3 days, $F(x)=1-e^{-x/3}$. Solving $u=1-e^{-x/3}$ gives $x=-3\ln(1-u)$. So we simulate waiting times with `-3 * np.log(1 - u)`, where `u` is a uniform draw. With 100,000 draws, the simulated mean is 3.007 (theory: 3) and the standard deviation 3.001 (theory: 3); the simulated probability of a wait of at most 3 days is 0.6311, versus 0.6321 exactly.


Inversion is perfect when we know $F^{-1}$ (exponential, Weibull, Cauchy…), but this is **almost never** the case for a *posterior*: we cannot even compute $F$.

**Method 2: rejection.** Suppose we know the target density $f$ (even up to a constant) and can simulate from a simpler distribution with density $g$, where $f(x)\le M\,g(x)$ for all $x$. The algorithm:

1. draw $X\sim g$ and $U\sim\mathcal U(0,1)$, independent;
2. **accept** $X$ if $U\le \dfrac{f(X)}{M\,g(X)}$, otherwise start again.

> 📐 **Theorem.** The accepted values have density $f$, and the probability of acceptance is $1/M$ (for a normalized $f$).
>
> *Proof.* The probability of drawing $X\in dx$ and accepting it is $g(x)\,dx\cdot\dfrac{f(x)}{Mg(x)}=\dfrac{f(x)}{M}dx$. Summed over $x$, it equals $\int\dfrac{f}{M}=\dfrac1M$: this is the probability of acceptance. The density of $X$ **given that it is accepted** is therefore $\dfrac{f(x)/M}{1/M}=f(x)$. $\square$

*Example.* Let us simulate the posterior $\mathrm{Beta}(8,4)$ from 6.1 with a uniform proposal on $[0,1]$ ($g=1$). We need $M\ge\max f$: the maximum of the density is reached at $\theta=(8-1)/(8+4-2)=0.7$ and equals $M\approx2.9351$, hence a theoretical acceptance probability of $1/M=0.3407$. Over 200,000 trials, the observed acceptance rate is 0.3428 (68,564 draws kept), the mean of the draws kept is 0.6665 (exact: 0.6667) and their standard deviation 0.1305 (exact: 0.1307).


Rejection works, but it is wasteful: about two draws out of three are thrown away. In dimension 10 or 100, the constant $M$ becomes astronomical and acceptance falls to almost zero: this is the **curse of dimensionality** (which the volume of the ball hinted at). We need another idea: Markov chains, in 6.3.

### 6.2.5 Importance sampling

When we want the probability of a **rare** event, naive simulation is hopeless: we wait a long time for a single success. Example: $P(Z>4)$ for $Z\sim\mathcal N(0,1)$, which equals $3.17\times10^{-5}$ (about one chance in 31,600). With 10,000 draws, we expect $0.3$ successes: most of the time, the naive estimator is 0.

The idea of importance sampling: **draw where the event happens**, then **correct** the bias with weights. To estimate $\mathbb E_f[g(X)]=\int g(x)f(x)dx$, we draw $X_i\sim h$ (another density, which puts more mass on the region of interest) and write
$$\int g(x)f(x)dx=\int g(x)\frac{f(x)}{h(x)}h(x)dx=\mathbb E_h\!\left[g(X)\,w(X)\right],\qquad w=\frac fh .$$
The estimator $\hat\theta=\frac1n\sum g(X_i)w(X_i)$ is therefore **unbiased** (the line above is the proof: we multiply and divide by $h$ inside the integral), provided that $h>0$ wherever $gf\ne0$. For $P(Z>4)$, we choose $h=\mathcal N(4,1)$: half of the draws exceed 4.


The standard deviation of the naive estimator ($5.8\times10^{-5}$) is larger than the very quantity we want to estimate ($3.2\times10^{-5}$), and 69% of the naive estimates are exactly 0. That of importance sampling ($6.8\times10^{-7}$) is 86 times smaller, which is equivalent to $86^2\approx7{,}400$ times more draws for the same precision. When we know the shape of the region of interest, the gain is colossal.

> ⚠️ **Choose $h$ with care.** A badly placed proposal can be as bad as the naive method: too far from the region of interest, a few draws carry almost all the weight and the estimate becomes unstable. We measure this degeneracy with the **effective sample size** (ESS), computed on the contributions $c_i=g(X_i)\,w(X_i)$:
> $$\mathrm{ESS}=\frac{\left(\sum_i c_i\right)^2}{\sum_i c_i^{2}},$$
> which equals $n$ if all the contributions are equal and 1 if a single draw carries everything. We will meet this idea of ESS again in 6.4. Let us vary the center $c$ of the proposal $h=\mathcal N(c,1)$ (the case $c=0$ is the naive method), with 300 repetitions of 10,000 draws:

| center $c$ | share of draws $>4$ | mean ESS | standard deviation of the estimator | relative error |
|---:|---:|---:|---:|---:|
| 0 | 0.0000 | 0.3 | $6.16\times10^{-5}$ | 1.946 |
| 2 | 0.0228 | 187.1 | $2.34\times10^{-6}$ | 0.074 |
| 3 | 0.1584 | 965.9 | $1.04\times10^{-6}$ | 0.033 |
| **4** | 0.4996 | **1,814.0** | $6.81\times10^{-7}$ | **0.022** |
| 5 | 0.8413 | 1,235.0 | $8.03\times10^{-7}$ | 0.025 |
| 6 | 0.9771 | 304.9 | $1.68\times10^{-6}$ | 0.053 |
| 8 | 1.0000 | 3.2 | $3.53\times10^{-5}$ | 1.114 |


The table tells the whole story. With $c=0$ (the naive method), practically no draw exceeds 4: the ESS is below 1 and the relative error is around 200%. As we move toward 4, the share of useful draws grows, the ESS reaches **its maximum around $c=4$** (about 1,800 "effective" draws out of 10,000) and the relative error falls to about 2%. But if we place the proposal **too far away** ($c=8$), all the draws exceed 4 and yet the estimator becomes bad again: the weights $f/h$ are tiny for almost all the draws and huge for rare values close to 4. The ESS collapses (about 3), and the relative error climbs back above 100%. **Centering the proposal right on the region of interest**, neither short of it nor beyond it, is the whole art.

### 6.2.6 Reducing the variance: doing better with the same draws

The error is $\sigma/\sqrt n$; rather than multiply $n$, we can **reduce $\sigma$**. Take an integral that we can compute by other means (to have a reference): $I=\int_0^1e^{-x^2}dx\approx0.746824$. Naive estimator: $f(U)=e^{-U^2}$ with $U\sim\mathcal U(0,1)$.

**Antithetic variates.** For each draw $U$, we also use $1-U$ (which is uniform too) and average the two: $\frac12[f(U)+f(1-U)]$.

> 📐 **Why it works.** If $\rho=\mathrm{Corr}(f(U),f(1-U))$, the variance of the mean of these two values is $\frac{\sigma^2}{2}(1+\rho)$ (volume I, section 2.3). For a **monotonic** function (decreasing here), $f(U)$ and $f(1-U)$ move in opposite directions: $\rho<0$, and the variance goes down (it would even be zero if $\rho=-1$). But be careful: we used **two** evaluations of $f$; an honest comparison is made with an equal number of evaluations.

**Control variate.** We know the exact expected value of a variable $h(U)$ correlated with $f(U)$ (here $h(U)=U$, with expected value $1/2$). We correct the estimator:
$$\hat I_c=\frac1n\sum\Big[f(U_i)-c\,\big(h(U_i)-\mathbb E[h]\big)\Big].$$
It remains unbiased for any fixed $c$, and its variance is smallest for $c^{*}=\mathrm{Cov}(f,h)/\mathrm{Var}(h)$, where it equals $(1-\rho^2)\,\sigma^2/n$ with $\rho=\mathrm{Corr}(f(U),h(U))$: the more $h$ resembles $f$, the more we gain.

**Stratification.** We cut $[0,1]$ into $K$ equal slices and draw the same number of points in each, which guarantees even coverage of the interval.

We compare the four methods on an equal budget ($n=1{,}000$ evaluations of $f$), repeating the experiment 500 times:

| method | mean | bias | standard deviation | variance gain |
|---|---:|---:|---:|---:|
| naive | 0.747244 | 0.000420 | 0.006639 | 1 |
| antithetic | 0.746821 | −0.000003 | 0.001311 | 25.6 |
| control variate | 0.746816 | −0.000008 | 0.000942 | 49.7 |
| stratified | 0.746838 | 0.000013 | 0.000645 | 105.9 |


All four methods are (almost) **unbiased** (the `bias` column is of the order of the simulation error: for the naive method, the standard deviation of a mean of 500 repetitions is about 0.0003), but their standard deviations differ: the `variance gain` column says how many times fewer draws we could have used for the same precision. Antithetic variates gain a factor of 26 (standard deviation divided by 5), the control variate a factor of 50, and stratification a factor of 106 (standard deviation divided by 10). They are very effective here because the function is smooth and monotonic. In real high-dimensional problems, the gain is more modest, and it can vanish if the technique does not suit the function. The lesson remains: **a little thought before simulating is often worth more than 100 times more computation**.

### 6.2.7 The bootstrap and the Bayesian bootstrap: two Monte Carlo methods you already know

The bootstrap of volume I (section 3.3.5) *is* a Monte Carlo method: instead of simulating from a theoretical distribution, we simulate from the **empirical distribution** (we resample the data with replacement). There is a "Bayesian" version: rather than drawing integers (the number of times each observation appears), we draw **continuous weights** $w\sim\mathrm{Dirichlet}(1,\dots,1)$ and compute the weighted statistic. The two give very similar results; the Bayesian bootstrap has the advantage of a direct interpretation: it is the *posterior* of a model with no parametric form, with a very diffuse prior.

Example: the **median** order value of the buyers acquired through the Shop channel (a statistic with no simple error formula). For 449 buyers, the observed median is \$67.92; the classic bootstrap gives a 95% interval of [64.62, 70.61] (standard deviation 1.56), the Bayesian bootstrap [64.66, 70.61] (standard deviation 1.55), practically the same.


> ✅ **Key takeaways (6.2).**
> - An expected value is computed by **averaging simulations**: $\hat\theta=\frac1n\sum g(X_i)$. Probabilities, integrals and posterior means are all expected values.
> - The error decreases like $\sigma/\sqrt n$: **100 times more draws for 10 times less error**. This rate does not depend on the dimension, hence the value of the method for complex problems.
> - To simulate a given distribution: **inversion** ($F^{-1}(U)$) if we know $F^{-1}$; **rejection** otherwise (efficient only in low dimension).
> - **Importance sampling** estimates rare events by drawing where they happen and correcting with weights $f/h$; the **ESS** detects degenerate weights.
> - **Antithetic variates, control variates and stratification** reduce the variance for the same number of draws.
> - The **bootstrap** is Monte Carlo on the empirical distribution; its Bayesian version draws Dirichlet weights.
> - When neither inversion nor rejection works (the general case for a posterior), **Markov chains** remain: section 6.3.

> 📒 **Practice.** Workbook, chapter 6: application 6.2, exercises 6.5 to 6.7.


## 6.3 MCMC: Metropolis-Hastings and Gibbs sampling

> 💡 **Intuition.** Imagine a blind hiker dropped into a mountain range, with instructions to **spend more time high up than low down**, in exact proportion to the altitude. The hiker cannot see the map: all they can do, at each step, is feel out a neighboring point and compare its altitude with that of their own position. The rule: *if the neighboring point is higher, I always go there; if it is lower, I go there with a probability equal to the ratio of the altitudes.* After a very long time, the proportion of time spent in each place is proportional to its altitude. That is **Metropolis**. The "altitude" is the posterior density; the proportion of time spent is the sample we are looking for.

### 6.3.1 Why Markov chains?

Consider the logistic regression of `repurchase_12m` on the offer, the channel and age (we will do it in 6.3.5). The posterior is
$$p(\beta\mid y)\;\propto\;\underbrace{\prod_{i}\sigma(x_i^\top\beta)^{y_i}\bigl(1-\sigma(x_i^\top\beta)\bigr)^{1-y_i}}_{\text{likelihood}}\;\times\;\underbrace{\prod_j\mathcal N(\beta_j;\,0,\,s^2)}_{\text{prior}}.$$
This is **no known distribution**: no conjugacy, no invertible cumulative distribution function, and the rejection method of 6.2.4 would be impractical in dimension 5. Worse: we do not even know the **normalizing constant** $p(y)$, which is an integral in dimension 5. But for any $\beta$ we can compute the **unnormalized** quantity above. MCMC methods (*Markov chain Monte Carlo*) need nothing more: they only look at **ratios** $p(\beta')/p(\beta)$, in which the constant cancels.

The general idea: instead of drawing *independent* points, build a **Markov chain** $\theta^{(1)},\theta^{(2)},\dots$ (each point depends only on the previous one, volume I, section 2.6.2), designed so that its **stationary distribution** is exactly the target distribution. After a warm-up period, the points of the chain are (correlated) draws from the target.

### 6.3.2 Markov chains: stationary distribution and reversibility

Reminder (volume I, 2.6.2): a chain with finitely many states and transition matrix $P$ ($P_{ij}=P(\text{going from }i\text{ to }j)$) has a **stationary distribution** $\pi$ if $\pi P=\pi$: if the chain has distribution $\pi$ at one moment, it still has it at the next. Under good conditions (the chain can go from any state to any state, and is not periodic: we say it is *ergodic*), the chain **converges** to $\pi$ wherever it starts, and the proportion of time spent in each state tends to $\pi$ (the ergodic theorem, accepted without proof).

How can we build a chain whose stationary distribution is a given $\pi$? With a simple sufficient condition.

> 📐 **Theorem (reversibility ⇒ stationarity).** If a transition matrix $P$ satisfies the **detailed balance equation**
> $$\pi_i\,P_{ij}=\pi_j\,P_{ji}\qquad\text{for all }i,j,$$
> then $\pi P=\pi$.
>
> *Proof.* The $j$-th component of $\pi P$ is $\sum_i\pi_iP_{ij}=\sum_i\pi_jP_{ji}=\pi_j\sum_iP_{ji}=\pi_j$, because each row of $P$ sums to 1. $\square$

The equation says: "*in the steady state, the flow from $i$ to $j$ equals the flow from $j$ to $i$*". If the flows balance for every pair of states, the population of each state is stable.

**Worked by hand: three channels.** Each week the owner chooses a channel to feature among 1 = Shop, 2 = Website, 3 = Social, and would like these choices, in the long run, to follow the weights $(2,5,3)$, that is, the distribution $\pi=(0.2,\,0.5,\,0.3)$. The owner applies the Metropolis rule: **propose** one of the two other channels at random (probability $\tfrac12$ each), then **accept** with probability $\alpha=\min\bigl(1,\ \pi_j/\pi_i\bigr)$, and otherwise stay put. Let us build the matrix:

- from 1 (weight 2): to 2, $\tfrac12\min(1,5/2)=\tfrac12$; to 3, $\tfrac12\min(1,3/2)=\tfrac12$; stay: $0$;
- from 2 (weight 5): to 1, $\tfrac12\cdot\tfrac25=0.2$; to 3, $\tfrac12\cdot\tfrac35=0.3$; stay: $0.5$;
- from 3 (weight 3): to 1, $\tfrac12\cdot\tfrac23=\tfrac13$; to 2, $\tfrac12\cdot1=0.5$; stay: $\tfrac16$.

Let us check detailed balance by hand: $\pi_1P_{12}=0.2\times0.5=0.1=\pi_2P_{21}=0.5\times0.2$ ✓; $\pi_1P_{13}=0.2\times0.5=0.1=\pi_3P_{31}=0.3\times\tfrac13$ ✓; $\pi_2P_{23}=0.5\times0.3=0.15=\pi_3P_{32}=0.3\times0.5$ ✓. A numerical calculation confirms all this: the largest deviation from detailed balance is zero up to rounding (around $10^{-17}$); the stationary distribution, found by linear algebra (volume I, section 1.1.3: the eigenvector associated with the eigenvalue 1), is indeed $(0.2,\,0.5,\,0.3)$; and a simulation of 100,000 steps of the chain, starting from channel 1, visits the channels with frequencies $(0.2009,\,0.5005,\,0.2986)$.


The three checks (eigenvector, detailed balance, simulation) agree: the chain visits each channel in proportion to its weight. Notice that we used only the **ratios** of weights $\pi_j/\pi_i$: the calculation would have been the same with weights $(20,50,30)$. This is exactly what will serve us when the normalizing constant is unknown.

### 6.3.3 The Metropolis-Hastings algorithm

Let us generalize to a continuous distribution with target density $\pi(\theta)$ (known up to a constant), in any dimension.

> **Metropolis-Hastings.** Choose a **proposal** distribution $q(\theta'\mid\theta)$ that we know how to simulate. Starting from $\theta^{(t)}$:
> 1. draw a **proposal** $\theta'\sim q(\cdot\mid\theta^{(t)})$;
> 2. compute the acceptance probability $$\alpha(\theta,\theta')=\min\left(1,\ \frac{\pi(\theta')\,q(\theta\mid\theta')}{\pi(\theta)\,q(\theta'\mid\theta)}\right);$$
> 3. draw $U\sim\mathcal U(0,1)$; if $U\le\alpha$: $\theta^{(t+1)}=\theta'$ (we **accept**), otherwise $\theta^{(t+1)}=\theta^{(t)}$ (we **stay**, and **count the value again**).

When the proposal is **symmetric** ($q(\theta'\mid\theta)=q(\theta\mid\theta')$, for example $\theta'=\theta+\text{Gaussian noise}$, the "random walk"), the ratio of the $q$ terms disappears and we recover the Metropolis rule of the previous example: $\alpha=\min(1,\pi(\theta')/\pi(\theta))$.

> 📐 **Theorem.** The Metropolis-Hastings chain satisfies detailed balance with respect to $\pi$; so $\pi$ is its stationary distribution.
>
> *Proof.* For $\theta\neq\theta'$, the transition density is $K(\theta,\theta')=q(\theta'\mid\theta)\,\alpha(\theta,\theta')$. Then
> $$\pi(\theta)K(\theta,\theta')=\pi(\theta)\,q(\theta'\mid\theta)\,\min\!\left(1,\frac{\pi(\theta')q(\theta\mid\theta')}{\pi(\theta)q(\theta'\mid\theta)}\right)=\min\bigl(\pi(\theta)q(\theta'\mid\theta),\ \pi(\theta')q(\theta\mid\theta')\bigr).$$
> The right-hand side is **symmetric** in $(\theta,\theta')$: it equals $\pi(\theta')K(\theta',\theta)$. This is detailed balance. It remains to check stationarity: for any set $A$, $\int\pi(\theta)K(\theta,A)\,d\theta=\int_A\left[\int\pi(\theta)K(\theta,\theta')d\theta\right]d\theta'+(\text{rejection mass})$. Thanks to detailed balance, the bracket equals $\pi(\theta')\int K(\theta',\theta)d\theta=\pi(\theta')\bigl(1-r(\theta')\bigr)$, where $r(\theta')$ is the probability of rejection at $\theta'$; the part of the chain that stays put (probability $r(\theta)$ at each $\theta$) contributes exactly $\int_A\pi(\theta')r(\theta')d\theta'$. The sum gives back $\int_A\pi$. $\square$
>
> For the chain actually to **converge** to $\pi$ from any starting point, it must also be irreducible (it can reach any region of positive probability) and aperiodic; this is the case as soon as the Gaussian random-walk proposal is used on a continuous space (a theorem we accept without proof; see the references at the end of the volume).

**The normalizing constant disappears.** In $\alpha$, $\pi$ appears only through the ratio $\pi(\theta')/\pi(\theta)$: we can replace $\pi$ by any function proportional to it (likelihood × prior, without the constant $p(y)$). To avoid numerical overflow and underflow, we always work with **logarithms**: we accept if $\log U<\log\pi(\theta')-\log\pi(\theta)$.

**First test: recover the $\mathrm{Beta}(8,4)$ distribution of 6.1.** We know the right answer (mean $2/3$, standard deviation $0.1307$), so we can judge the algorithm. Here it is in dimension 1, as it is written in practice (the target density appears only through its logarithm, unnormalized):

```python
from scipy import stats

def metropolis_1d(logp, x0, n, step, rng):
    """Random-walk Metropolis in dimension 1: proposal x' = x + step * N(0, 1)."""
    x, lp = x0, logp(x0)
    chain = np.empty(n)
    accepted = 0
    for i in range(n):
        prop = x + step * rng.standard_normal()
        lpp = logp(prop)
        if np.log(rng.random()) < lpp - lp:               # acceptance criterion, in logarithms
            x, lp = prop, lpp
            accepted += 1
        chain[i] = x                                      # count the value again even if we refused
    return chain, accepted / n
```


Run for 20,000 steps from $x_0=0.5$ with a step of 0.2 (acceptance rate: 0.589), and after throwing away the first 1,000 points, the chain reproduces the target distribution: mean 0.6674 (exact 0.6667), standard deviation 0.1334 (exact 0.1307), 5%, 50% and 95% quantiles of 0.4321, 0.6779 and 0.8656 (exact: 0.4356, 0.6762 and 0.8649). Everything agrees to within about a hundredth. (The Kolmogorov-Smirnov test gives a small statistic; its p-value would be misleading here, because the points of a chain are **correlated** and the test assumes independent observations.) To understand the role of the **step**, let us compare several.

### 6.3.4 Tuning the algorithm: the step of the random walk

The only setting of the random walk is the **step** (the standard deviation of the proposal). It must be chosen with care:

- **step too small**: almost all proposals are accepted, but they are tiny; the chain crawls and takes an enormous time to explore the distribution;
- **step too large**: almost all proposals fall in regions of low density and are rejected; the chain stays stuck in place;
- **intermediate step**: a good compromise.

To *measure* the quality of the exploration, we use the **effective sample size** (ESS), which we will see again in 6.4: $n$ **correlated** points of a chain are worth only $\mathrm{ESS}=\dfrac{n}{1+2\sum_{k\ge1}\rho_k}$ independent points, where $\rho_k$ is the autocorrelation of the chain at lag $k$ (see chapter 4 for the notion of autocorrelation; in practice, we stop the sum at the first negative autocorrelation). Over 20,000 steps for the $\mathrm{Beta}(8,4)$ distribution, we get:

| step | acceptance rate | ESS | ESS / $n$ | autocorr. at lag 1 | mean |
|---:|---:|---:|---:|---:|---:|
| 0.01 | 0.970 | 25 | 0.001 | 0.997 | 0.6900 |
| 0.05 | 0.876 | 444 | 0.023 | 0.944 | 0.6773 |
| **0.20** | 0.594 | **3,731** | 0.196 | 0.675 | 0.6662 |
| **0.50** | 0.307 | **3,593** | 0.189 | 0.686 | 0.6649 |
| 2.00 | 0.083 | 870 | 0.046 | 0.909 | 0.6612 |
| 10.00 | 0.017 | 217 | 0.011 | 0.978 | 0.6751 |


We read: with a step of 0.01, the acceptance rate is close to 1 but the ESS is tiny (the chain hardly moves); with a step of 10, the acceptance rate collapses (only 1.7% of the proposals are accepted, the others almost always landing where the density is negligible) and the ESS is 217, seventeen times lower than at the optimum; the optimum lies around a step of 0.2 to 0.5 (an ESS of about 3,600 to 3,700, or 19 to 20% of $n$), with an acceptance rate of 30 to 60%. Note that **the acceptance rate alone is not enough to judge a setting**: it is 97% with the step of 0.01 (bad) and 59% with the step of 0.2 (good). The ESS is the real judge. Here are the corresponding traces (for steps 0.01, 0.2 and 10).


![Three traces of the Metropolis random walk for the Beta(8, 4) distribution, with three different steps. Step too small: the chain crawls slowly. Good step: the chain explores the whole high-density region. Step too large: the chain stays stuck on plateaus for long stretches.](figures/ch06-mh-step.png)

> 💡 **Reading a trace.** A good trace looks like a **"hairy caterpillar"**: a cloud of points oscillating irregularly around a central value, with no trend. A **crawling** trace (step too small) looks like a smooth curve that drifts slowly; a trace with **plateaus** (step too large) has long flat segments (the chain stays stuck on its refusals). We will see in 6.4 how to make this impression objective.

> 📐 **Rules of thumb.** In dimension 1, an acceptance rate of about 44% is optimal for a target close to normal; in high dimension, theoretical results (Roberts, Gelman and Gilks, 1997) give an optimal rate of about **23%**, obtained with a Gaussian proposal of covariance $\dfrac{2.38^2}{d}\,\hat\Sigma$, where $d$ is the dimension and $\hat\Sigma$ an estimate of the covariance of the target distribution. We will use this rule for the logistic regression.

### 6.3.5 A complete example: Bayesian logistic regression of repurchase

Let us move on to the real problem. We model repurchase within 12 months by
$$y_i\sim\mathrm{Bernoulli}\bigl(\sigma(\eta_i)\bigr),\qquad \eta_i=\beta_0+\beta_1\,\text{offer}_i+\beta_2\,\text{Social}_i+\beta_3\,\text{Website}_i+\beta_4\,\text{age}_i,$$
where $\sigma(u)=1/(1+e^{-u})$, the Shop is the reference channel and age is **standardized** (centered, divided by its standard deviation: one unit = one standard deviation). (Logistic regression is studied in chapter 2, section 2.2; here we are interested in how to **estimate it** with a Bayesian method.) Prior: $\beta_j\sim\mathcal N(0,\,2.5^2)$ for all the coefficients, a "weakly informative" prior (6.1.6): it makes extreme odds ratios (beyond $e^{\pm 5}$) unlikely without constraining too much.


```python
def log_post(beta):
    eta = Xm @ beta
    log_lik = np.sum(y * eta - np.logaddexp(0, eta))       # sum of y*eta - log(1 + exp(eta))
    log_prior = -0.5 * np.sum(beta**2) / 2.5**2            # normal prior centered at 0, standard deviation 2.5
    return log_lik + log_prior
```


The **log-posterior** takes just a few lines: that is all the modeling. (The table `X` contains a column of ones, the offer, the standardized age and the indicators of the Social and Website channels; there are 2,000 customers, 50.9% of whom bought again.) To put the result in context, the point of reference is the maximum likelihood estimate, supplied by `statsmodels`. What remains is to build the chain. We use a random walk with a **multivariate Gaussian proposal** of covariance $\frac{2.38^2}{d}\hat\Sigma$, where $\hat\Sigma$ is the covariance of the coefficients estimated by maximum likelihood (the inverse of the negative Hessian of the log-likelihood, which statsmodels supplies): it is a good "first sketch" of the shape of the posterior. To be able to diagnose convergence in 6.4, we run **four chains** from dispersed starting points.


The acceptance rates of the four chains (0.284, 0.297, 0.293, 0.274) are close to the theoretical value. The first 1,000 iterations of each chain (the "warm-up") are discarded, which leaves $4\times5{,}000=20{,}000$ draws. Here is the posterior summary, next to maximum likelihood:

| coefficient | MLE | MLE std. error | posterior mean | posterior std. dev. | 95% credible interval | ESS |
|---|---:|---:|---:|---:|---|---:|
| constant | 0.034 | 0.100 | 0.033 | 0.098 | [−0.162, 0.227] | 1,281 |
| offer | 0.493 | 0.091 | 0.493 | 0.089 | [0.316, 0.663] | 1,276 |
| age (standardized) | −0.163 | 0.046 | −0.163 | 0.045 | [−0.256, −0.076] | 1,114 |
| Social | −0.463 | 0.116 | −0.459 | 0.113 | [−0.681, −0.232] | 1,158 |
| Website | −0.168 | 0.120 | −0.163 | 0.118 | [−0.393, 0.073] | 1,205 |


The posterior means are **almost identical** to the maximum likelihood estimates, and the posterior standard deviations are almost the MLE standard errors (this is the Bernstein-von Mises theorem of 6.1.6 at work: with 2,000 observations and a wide prior, posterior and likelihood merge). The ESS values are about 1,100 to 1,300 for 20,000 draws (the ESS is only about 6% of the number of draws: the points of a random walk are strongly correlated). This is enough: the simulation error on a posterior mean is $\sigma/\sqrt{\mathrm{ESS}}\approx0.089/\sqrt{1{,}276}\approx0.0025$ for the offer coefficient, less than 3% of its posterior uncertainty. (We will come back in 6.4 to what makes an ESS "sufficient".)

The key point of the Bayesian approach is that we **now own draws from the joint posterior** of the five coefficients: anything we want to compute becomes an average over these draws, with no formula. For example, the **odds ratio** of the offer (median 1.639, 95% credible interval [1.372, 1.940]) and, above all, the **effect of the offer on the probability of repurchase** for a reference customer (acquired through the Shop, of average age): +0.120, 95% interval [+0.078, +0.161], to be compared with the raw difference in frequencies of 6.1.4 (+0.122). To get it, we simply transform each draw $(\beta_0,\beta_1)$ into $\sigma(\beta_0+\beta_1)-\sigma(\beta_0)$ and summarize the 20,000 values obtained.


Here are four sentences we can now write, each with its figure: the odds ratio of the offer is about 1.6; the probability that it exceeds 1 is almost certainty; the probability that it exceeds 1.5 is 83.6%; and the effect of the offer on the repurchase probability of an average customer is about 12 points, consistent with the raw estimate of 6.1.4 (since the offer was given at random, adjusting for channel and age changes almost nothing, as expected). To finish, a chart: for each coefficient, the credible interval and the maximum likelihood confidence interval.


![For each of the five coefficients of the logistic regression of repurchase, the 95% credible interval obtained by MCMC (blue) and the 95% maximum likelihood confidence interval (orange). The two approaches coincide almost exactly.](figures/ch06-logit-bayes.png)

> 🧪 **How good are these estimates? The simulation answers.** Since the data are simulated, we know the generator's true parameters: an effect of the offer of **+0.55** on the logit, an advantage of the Shop of +0.3 over the two other channels (so −0.3 for Social and for Website), and an effect of age of −0.015 per year. Our estimate for the offer (0.49) is **below 0.55** but compatible with it (the credible interval is about ±0.17). The effect of age (−0.163 per standard deviation, or $-0.163/10.5\approx-0.0155$ per year) recovers the programmed −0.015, and the channel intervals contain the programmed values ($-0.3$ for both Social and Website). But there is a **systematic** reason, and not just chance, why the effect of the offer is slightly underestimated: the generator uses two latent factors (taste for the products, sensitivity to service) that also influence repurchase and that our model **does not observe**. Omitting explanatory variables *attenuates* the coefficients of a logistic regression, even when those variables are independent of the offer (this is the "non-collapsibility" of the odds ratio). Let us check it on a very large sample simulated with the same kind of formula (400,000 observations, true coefficient 0.55): without the latent factors in the model, the estimated coefficient of the offer is 0.499; with them, 0.548.


Without the latent factors, the expected coefficient is therefore about 0.50: our estimate of 0.49 is just what the theory predicts. This is a fine example of a model that is well estimated but **misspecified**: the estimate is correct for the question put to the model, which is not exactly the generator's.

### 6.3.6 Gibbs sampling

When the parameter has several components, $\theta=(\theta_1,\dots,\theta_d)$, it is sometimes easy to simulate each component **given all the others** (that is, from its **full conditional distribution**), even if the joint distribution is complicated. The Gibbs sampler turns this into an algorithm: at each iteration, we update the components one after the other.

> **Gibbs.** Starting from $\theta^{(t)}$: draw $\theta_1^{(t+1)}\sim p(\theta_1\mid\theta_2^{(t)},\dots,\theta_d^{(t)})$, then $\theta_2^{(t+1)}\sim p(\theta_2\mid\theta_1^{(t+1)},\theta_3^{(t)},\dots)$, and so on up to $\theta_d$.

> 📐 **Gibbs is a special case of Metropolis-Hastings, with acceptance 1.** Let us update component $j$ with the proposal $q(\theta'\mid\theta)=\pi(\theta'_j\mid\theta_{-j})$ (the other components unchanged). The acceptance ratio is
> $$\frac{\pi(\theta')q(\theta\mid\theta')}{\pi(\theta)q(\theta'\mid\theta)}=\frac{\pi(\theta'_j\mid\theta_{-j})\,\pi(\theta_{-j})\;\pi(\theta_j\mid\theta_{-j})}{\pi(\theta_j\mid\theta_{-j})\,\pi(\theta_{-j})\;\pi(\theta'_j\mid\theta_{-j})}=1,$$
> since $\pi(\theta)=\pi(\theta_j\mid\theta_{-j})\pi(\theta_{-j})$. The proposal is therefore **always accepted**, and the theorem of 6.3.3 guarantees that $\pi$ is stationary.

**Example 1: the bivariate normal distribution.** Let us simulate $(X,Y)$ with correlation $\rho$ (marginal distributions $\mathcal N(0,1)$). The conditional distributions are known: $X\mid Y=y\sim\mathcal N(\rho y,\,1-\rho^2)$, and symmetrically. Gibbs alternates between the two. This is also a chance to see its **weak point**: if the components are strongly correlated, each move can only go along one axis, and the chain advances in tiny zigzags.

```python
def gibbs_binormal(rho, n, rng):
    x = y = 0.0
    s = np.sqrt(1 - rho**2)
    out = np.empty((n, 2))
    for i in range(n):
        x = rng.normal(rho * y, s)                            # X | Y
        y = rng.normal(rho * x, s)                            # Y | X
        out[i] = (x, y)
    return out
```


Over 20,000 iterations (1,000 discarded), the results are:

| true $\rho$ | estimated correlation | standard deviation of $X$ | autocorr. at lag 1 | ESS of $X$ (out of 19,000) |
|---:|---:|---:|---:|---:|
| 0.00 | −0.003 | 0.997 | −0.006 | 19,000 |
| 0.50 | 0.493 | 1.001 | 0.246 | 11,638 |
| 0.90 | 0.902 | 1.003 | 0.816 | 1,966 |
| 0.99 | 0.990 | 1.011 | 0.980 | 177 |

The estimated correlations recover the values of $\rho$, and the standard deviations are close to 1, as expected. But look at the ESS: with $\rho=0$ the draws are independent (ESS close to $n$), whereas with $\rho=0.9$ it falls to about 2,000, and with $\rho=0.99$ it collapses to fewer than 200 effective draws out of 19,000 (1% of the total): **correlation between components ruins Gibbs**. This is why we **reparametrize** (decorrelate the parameters) or use more sophisticated methods such as HMC (6.3.7).

**Example 2: a normal distribution with unknown mean and variance.** In 6.1.8, we made the (convenient) assumption that the standard deviation $\sigma$ of the log order value was *known*. Let us drop it. The data: the logarithms of the order values of the 449 buyers acquired through the Shop channel. The model: $y_i\sim\mathcal N(\mu,\sigma^2)$, with **independent** priors $\mu\sim\mathcal N(4,\,10^2)$ (very wide) and the **precision** $\tau=1/\sigma^2\sim\mathrm{Gamma}(a_0=0.01,\ b_0=0.01)$ (very diffuse). The full conditional distributions are known:

- $\mu\mid\tau,y\sim\mathcal N(\mu_n,v_n)$ with $\dfrac1{v_n}=\dfrac1{\tau_0^2}+n\tau$ and $\mu_n=v_n\left(\dfrac{\mu_0}{\tau_0^2}+\tau\,n\bar y\right)$ (this is the Normal-Normal formula of 6.1.8, with $\sigma^2=1/\tau$);
- $\tau\mid\mu,y\sim\mathrm{Gamma}\!\left(a_0+\dfrac n2,\ b_0+\dfrac12\sum_i(y_i-\mu)^2\right)$ (same calculation as Gamma-Poisson: multiply the terms in $\tau^{\cdot}e^{-\cdot\tau}$).

There is **no closed formula** for the joint distribution of $(\mu,\sigma)$ with these independent priors; Gibbs gives us draws from it. We alternate the draw of $\mu$ and that of $\tau$ with the two formulas above, 11,000 times, deliberately starting from a very bad point ($\mu=0$, $\tau=1$) and discarding the first 1,000 points. For the 449 buyers (mean log order value 4.2183, sample standard deviation 0.3758), we get a posterior mean of 4.2182 for $\mu$ (95% interval [4.1838, 4.2529]) and of 0.3766 for $\sigma$ ([0.3525, 0.4023]).


These results agree with the classical Student calculation (interval for $\mu$: [4.1834, 4.2532]). The ESS values (10,000 for $\mu$ and 9,629 for $\sigma$, out of 10,000 draws) are very close to the number of draws: here $\mu$ and $\sigma$ are almost independent in the posterior (correlation close to 0), so Gibbs is nearly perfect. And we can finally compare with the truth: the generator combines a noise of 0.35, the effect of the latent factor $F_1$ (standard deviation 0.12) and that of age ($0.008\times10.5\approx0.084$), for a total standard deviation of $\sqrt{0.35^2+0.12^2+0.084^2}\approx0.379$, and a mean log order value of 4.22 for the Shop. The posterior contains both.

### 6.3.7 In practice: PyMC, Stan and HMC (not run)

In real projects, we do not write our samplers by hand. The libraries **PyMC** (Python) and **Stan** (a dedicated language, accessible from Python, R, etc.) let you describe the model and take care of the inference. They use a method far more powerful than the random walk: **Hamiltonian Monte Carlo** (HMC), and its adaptive variant NUTS. The idea: instead of proposing a step at random, we **simulate the motion of a ball** rolling on the surface $-\log\pi(\theta)$, using the **gradient** of $\log\pi$ (volume I, section 1.2); it travels far, in the right direction, and the proposals are accepted most of the time. In high dimension, the gap in efficiency with the random walk is considerable.

> ⚠️ **Not run.** PyMC and Stan **are not installed** in the environment used to write this book. The two blocks of code below are therefore **shown without having been run**; their expected result is that of section 6.3.5 (same model, same priors), but we could not check it here.

```python
import pymc as pm

with pm.Model() as model:
    beta = pm.Normal("beta", mu=0, sigma=2.5, shape=5)           # the same prior as in 6.3.5
    eta = pm.math.dot(Xm, beta)
    pm.Bernoulli("repurchase", logit_p=eta, observed=y)
    trace = pm.sample(2000, tune=1000, chains=4, random_seed=1)  # NUTS by default
```

```text
data { int<lower=0> n; matrix[n, 5] X; array[n] int<lower=0, upper=1> y; }
parameters { vector[5] beta; }
model {
  beta ~ normal(0, 2.5);
  y ~ bernoulli_logit(X * beta);
}
```

Understanding what PyMC and Stan do for you means understanding this chapter: a log-posterior (which you have just written in a few lines), an algorithm that explores its surface, and diagnostics to find out whether it explored well (6.4).

> ✅ **Key takeaways (6.3).**
> - When the posterior is not a known distribution, we **simulate it with a Markov chain** whose stationary distribution is the target. Only the ratio $\pi(\theta')/\pi(\theta)$ is needed: the normalizing constant disappears.
> - **Metropolis-Hastings**: propose, compute $\alpha=\min\!\bigl(1,\frac{\pi(\theta')q(\theta|\theta')}{\pi(\theta)q(\theta'|\theta)}\bigr)$, accept or stay. It satisfies **detailed balance**, so $\pi$ is stationary.
> - The **step** of the random walk must be tuned: too small, we crawl; too large, we get stuck; in high dimension, aim for 23% acceptance with a covariance $2.38^2\hat\Sigma/d$.
> - The points of a chain are **correlated**: judge them by the **ESS**, not by their number. Discard a **warm-up** period.
> - **Gibbs** updates one component at a time from its conditional distribution (acceptance 1); it suffers when the components are strongly correlated.
> - Once we have the draws, **everything** is computed by averaging: odds ratios, effects on probabilities, threshold probabilities, predictions.
> - PyMC and Stan (HMC/NUTS) do this better and faster, but they do not excuse you from **checking** the result (6.4).

> 📒 **Practice.** Workbook, chapter 6: application 6.3, exercises 6.8 and 6.9.


## 6.4 Checking Bayesian models

> 💡 **Intuition.** A pilot does not take off without a checklist: fuel, flaps, instruments. A Bayesian analyst should do the same, because **two things can go wrong**, and they are independent: (1) *the algorithm* may have explored the posterior badly (the chain has not converged), and (2) *the model* may be wrong (the posterior, even perfectly computed, answers a badly posed question). We saw an example of the second in 6.1.8: a Poisson model whose intervals were too narrow. This section gives you the tools to detect both.

In everything that follows, an MCMC sample is never "good by nature": we **show** that it is good, or at least that it gives no sign of ill health. A diagnostic that passes does not prove convergence (we can never prove that a chain has explored everything), but a diagnostic that fails proves there is a problem.

### 6.4.1 Has the algorithm converged? Convergence diagnostics

We go back to the four chains of the logistic regression of 6.3.5, started from **dispersed** points. The first diagnostic, and the most telling, is a picture: the **trace** of each chain, and the distribution of the values taken, chain by chain.


![Left: the trace of the offer coefficient for the four chains started from dispersed points. The gray area is the warm-up, which is discarded. Right: after the warm-up, the histograms of the four chains overlap.](figures/ch06-traces-four-chains.png)

What we are looking for (and what we see here): (i) **the four chains, started from very different points, end up in the same region** after a few dozen or a few hundred iterations (this is the *warm-up*, also called *burn-in*, which we discard); (ii) **they mix**: we can no longer tell which chain each point comes from; (iii) the histograms of the four chains **coincide**. Yet the picture is not enough: a trace can look "stationary" to the eye while the chain is exploring barely a corner of the distribution. We put a number on it with the **Gelman-Rubin $\widehat R$**.

> 📐 **The idea of $\widehat R$ (R-hat).** If $m$ chains of length $n$ have converged to the same distribution, the variability **between** the chains should not exceed the variability **within** each chain. Let $\bar\theta_j$ and $s_j^2$ be the mean and variance of chain $j$, and $\bar\theta$ the overall mean. We compute
> $$W=\frac1m\sum_j s_j^2\quad(\text{within-chain variance}),\qquad B=\frac{n}{m-1}\sum_j(\bar\theta_j-\bar\theta)^2\quad(\text{between-chain variance}),$$
> then the best estimate of the variance of the target distribution, $\widehat{\mathrm{var}}^+=\dfrac{n-1}{n}W+\dfrac Bn$, which **overestimates** that variance as long as the chains have not converged. We set
> $$\widehat R=\sqrt{\frac{\widehat{\mathrm{var}}^+}{W}}\ \ge\ 1\ \text{(approximately)}.$$
> If the chains are well mixed, $B/n$ is negligible compared with $W$ and $\widehat R\approx1$; if each one is stuck in a different corner, $B/n$ is no longer negligible compared with $W$ and $\widehat R$ rises clearly above 1. Today we use the **"split"** version (*split*-$\widehat R$): each chain is cut into two halves before the calculation, which also detects a chain that drifts slowly (its two halves do not look alike). The current recommendation is $\widehat R<1.01$ (the old threshold of 1.1 is considered too lax).


The following table gives the $\widehat R$ of each coefficient, with and without the warm-up, and the total ESS:

| coefficient | $\widehat R$ (warm-up included) | $\widehat R$ (warm-up discarded) | ESS |
|---|---:|---:|---:|
| constant | 1.0037 | 1.0010 | 1,281 |
| offer | 1.0064 | 1.0023 | 1,276 |
| age | **1.0163** | 1.0009 | 1,114 |
| Social | 1.0022 | 1.0037 | 1,158 |
| Website | 1.0043 | 1.0024 | 1,205 |

Two lessons. First, **discarding the warm-up improves the diagnostic**: if we keep the first 1,000 iterations, the $\widehat R$ of age is 1.016 (above the threshold of 1.01); once the warm-up is removed, all five $\widehat R$ values are below 1.004: the four chains say the same thing. (The effect is modest here because the distribution is almost Gaussian and the chain settles into it quickly; in a harder model, the warm-up can make the difference between $\widehat R=1.5$ and $\widehat R=1.00$.) Second, the **ESS** values are around 1,100 to 1,300: to estimate a mean or a 95% credible interval, the usual rule is to aim for at least 400 to 1,000, and we are above that. (Extreme quantiles need more.)

> ⚠️ **What our ESS simplifies.** We add up the ESS of each chain. Software packages (Stan, ArviZ) use a version that combines the autocorrelations of all the chains with rank transformations: it is more reliable for heavy-tailed distributions. For our needs, the order of magnitude is the same.

**What happens when convergence fails?** A diagnostic is only worth something if you have seen, at least once, what it looks like when it detects something. Take a target distribution with **two humps**, an equal mixture of $\mathcal N(-4,1)$ and $\mathcal N(4,1)$ (exact mean: 0), and run four Metropolis chains from the starting points $-6,-2,2,6$, with a small step (0.5), then a large one (6):

| step | means of the 4 chains | overall mean | $\widehat R$ | ESS |
|---:|---|---:|---:|---:|
| 0.5 | −4.08, 3.71, 4.06, 3.92 | 1.90 | **3.072** | 546 |
| 6.0 | −0.16, 0.16, −0.28, 0.17 | −0.03 | 1.002 | 1,430 |


With the small step, each chain gets **trapped in one hump**: one chain stayed around $-4$, the three others around $+4$; the overall mean is 1.90 instead of 0; and $\widehat R$ is 3.07, very far from 1. Notice that the ESS (546) looks respectable: it is computed chain by chain and does not see that a hump is missing. **Only the comparison between chains (the $\widehat R$) raises the alarm.** Worse still: if we had run *only one chain*, we would have found a mean close to $-4$ or $+4$ with a nice narrow credible interval, **completely wrong**: nothing in a single chain signals that a hump is missing. This is why we always run **several chains from dispersed starting points**. With the large step, the chains jump from one hump to the other: $\widehat R=1.002$ and the overall mean (−0.03) is close to 0.

> 💡 **The most important diagnostic: several dispersed chains.** Almost all convergence problems show up when we compare chains started from different points. **Never settle for a single chain.**

### 6.4.2 Is the model plausible? Posterior predictive checks

Even if the chain is perfect, the model can be wrong. The common-sense test is this: **if the model were true, would the data it simulates look like the real data?** This is the **posterior predictive check**.

> **Procedure.** (1) Draw a set of parameters $\theta^{(s)}$ from the posterior. (2) Simulate a **replicated dataset** $y^{\mathrm{rep},(s)}$ with this $\theta^{(s)}$, of the same size as the observed data. (3) Compute a **test statistic** $T$ (a feature that worries us: variance, maximum, proportion of zeros…) on each replicated dataset. (4) Compare the observed $T(y)$ with the distribution of the $T(y^{\mathrm{rep}})$. The **Bayesian p-value** $p_B=P\bigl(T(y^{\mathrm{rep}})\ge T(y)\mid y\bigr)$ is the fraction of replicates at or above the observed value: a value close to 0 or 1 signals a disagreement.

*Note:* this is not a test in the sense of volume I: $p_B$ is not uniform when the model is true (it is conservative, because the data are used twice: to fit the model and to test it). We use it as an **indicator of disagreement**, not as a decision threshold.

**Back to the Poisson model of 6.1.8.** We had modeled the annual number of orders `orders_per_year` of the 504 customers acquired through the Shop channel by a Poisson distribution with a common parameter $\lambda$, and obtained the posterior $\mathrm{Gamma}(2{,}087,\ 504.5)$. It looked perfect: a narrow interval. Let us put it to the test: we draw 2,000 values of $\lambda$ from this posterior, simulate for each one a dataset of 504 Poisson counts, and compare three statistics of these replicated datasets with the observed values.

| statistic | observed | replicates: mean | replicates: 2.5% – 97.5% | Bayesian $p$ |
|---|---:|---:|---|---:|
| variance / mean | 3.324 | 1.000 | [0.879, 1.127] | 0.0 |
| share of zeros | 0.109 | 0.016 | [0.006, 0.030] | 0.0 |
| maximum | 21 | 11.541 | [10, 14] | 0.0 |


The verdict is final. The observed variance is **3.3 times the mean**, whereas the datasets replicated by the Poisson model have a ratio close to 1. The model simulates **neither as many zeros** (11% observed, about 1.6% replicated) **nor such large values** (observed maximum of 21, versus 11.5 on average in the replicates, with a 95% interval of [10, 14]). All three $p_B$ are 0: not one replicate out of 2,000 reaches the data. **The Poisson model is rejected**, and the reason is the one we suspected: customers are heterogeneous.

**Repair: the negative binomial distribution.** We assume that the Poisson parameter **varies from one customer to another** according to a gamma distribution. When we integrate out this variation (a Gamma-Poisson mixture, already met in chapter 2, section 2.3.3), the number of orders follows a **negative binomial** distribution with mean $\mu$ and dispersion parameter $k$: $\mathrm{Var}=\mu+\mu^2/k$. When $k\to\infty$, we recover Poisson; the smaller $k$ is, the stronger the overdispersion. There is no conjugacy any more, so… we use our MCMC. Let us parametrize $\theta=(\log\mu,\log k)$ to work on real numbers, with wide priors $\log\mu\sim\mathcal N(1,2^2)$ and $\log k\sim\mathcal N(0,2^2)$.


The chains are healthy (acceptance rates of 0.35 to 0.37; $\widehat R$ of 1.0029 for $\log\mu$ and 1.0019 for $\log k$; ESS of 1,951 and 2,241). The posterior mean of $\mu$ is 4.134 (95% interval [3.817, 4.457]); the dispersion $k$ has median 1.817 (interval [1.513, 2.199]), far from the infinity of Poisson. Note above all that **the credible interval of the mean is wider than that of the Poisson model** (width 0.639 versus 0.355): the Poisson model **underestimated the uncertainty** by placing it all on a single mean, when customers vary. This is the typical effect of a model that is too simple: intervals that are too narrow. Since the data are simulated, the truth is known: the generator does use a dispersion of $k=2$ (with, in addition, other sources of heterogeneity such as taste for the products and age), so the estimated $k$ is consistent. Let us check the repaired model again with the same statistics:

| statistic | observed | replicates: mean | replicates: 2.5% – 97.5% | Bayesian $p$ |
|---|---:|---:|---|---:|
| variance / mean | 3.324 | 3.287 | [2.653, 4.049] | 0.434 |
| share of zeros | 0.109 | 0.117 | [0.083, 0.155] | 0.667 |
| maximum | 21 | 22.964 | [17, 32] | 0.714 |


![Posterior predictive check of two models for the annual number of orders of customers from the Shop channel. Top, the Poisson model: the histograms of the three replicated statistics (variance over mean, share of zeros, maximum) are far from the observed value (red line). Bottom, the negative binomial: the observed value sits in the middle of the replicates.](figures/ch06-ppc-poisson-negbin.png)

This time, the three observed statistics fall **in the middle** of the replicates (the $p_B$ are far from 0 and 1). The figure sums up the moral: at the top, the data (red line) are outside the cloud of Poisson replicates; at the bottom, they are inside that of the negative binomial. **The model is not "proved true"** (none ever is), but it has passed three tests that the other failed.

> ⚠️ **Choosing your test statistics.** A predictive check only detects the flaws you thought of testing. Choose statistics that **are not directly fitted** by the model (the mean, which the model reproduces by construction, would reveal nothing) and that match your **worries**: tails, zeros, skewness, dependence over time, etc.

### 6.4.3 Is the prior reasonable? The *prior* predictive check

Even before looking at the data, we can ask what **the prior alone implies**. We simulate parameters from the prior, then data from the model: this gives the **prior predictive** distribution. If it gives huge probabilities to absurd scenarios, the prior is badly chosen.

For the logistic regression of repurchase, let us look at what wider and wider priors $\beta_j\sim\mathcal N(0,s^2)$ mean, by computing, for each draw of $\beta$, the **predicted proportion of customers who buy again** (the actual observed repurchase rate is 0.509):

| standard deviation $s$ of the prior | predicted rate (5% – 95%) | draws with rate $<5$% or $>95$% | customers with $p<1$% or $>99$% (on average) |
|---:|---|---:|---:|
| 0.5 | [0.28, 0.71] | 0.0% | 0.0% |
| 1.5 | [0.12, 0.90] | 2.8% | 8.6% |
| 2.5 | [0.05, 0.94] | 9.2% | 28.7% |
| 10 | [0.01, 0.99] | 19.3% | 79.2% |


How to read it: with $s=0.5$, the prior is **too tight**: it allows practically only rates between 30% and 70%, although we do not know in advance that they lie in this range. With $s=10$, the prior is **absurd**: on average, **79% of the customers** have an individual repurchase probability below 1% or above 99%, and in one draw out of five the overall rate is below 5% or above 95%. There is nothing "ignorant" about that: it is a very strong opinion, which we have no reason to hold. The choice $s=2.5$ of section 6.3.5 is already **generous** (29% of customers with an extreme individual probability), and $s=1.5$ more cautious (9%). Both allow a **wide range of overall rates** without tipping into the extreme; we will check in 6.4.4 that the choice between them does not influence our conclusions. Here is the picture:


![Overall repurchase rate predicted by the prior alone, for three widths of the prior on the logistic regression coefficients. Too tight (left): all the models predict roughly the same rate. Reasonable (middle): a broad range of plausible rates. Too wide (right): the mass piles up near 0 and 1, absurd scenarios.](figures/ch06-prior-predictive.png)

> 💡 **Rule of thumb.** We cannot check a prior against the data (that would be using them twice), but we can check its **consequences** for quantities we understand (a rate, a mean, a duration). If the prior produces scenarios you would find ridiculous, tighten it.

### 6.4.4 Comparing models: Bayes factor and WAIC

**The Bayes factor.** Let us compare two models (or two hypotheses) $H_0$ and $H_1$ with Bayes' theorem applied to models:
$$\frac{P(H_1\mid y)}{P(H_0\mid y)}=\underbrace{\frac{p(y\mid H_1)}{p(y\mid H_0)}}_{\text{Bayes factor }\mathrm{BF}_{10}}\times\frac{P(H_1)}{P(H_0)},$$
where $p(y\mid H)=\int p(y\mid\theta,H)\,p(\theta\mid H)\,d\theta$ is the **marginal likelihood** (the average of the likelihood over the prior). The $\mathrm{BF}_{10}$ measures how far the data shift the odds in favor of $H_1$.

*Worked by hand.* A coin (or an offer) gives $y$ successes in $n$ trials. $H_0$: $\theta=0.5$ exactly. $H_1$: $\theta$ is unknown, with a uniform prior on $[0,1]$. Then $p(y\mid H_0)=\binom ny0.5^n$ and
$$p(y\mid H_1)=\binom ny\int_0^1\theta^y(1-\theta)^{n-y}d\theta=\binom ny B(y+1,n-y+1)=\frac1{n+1}.$$
(A remarkable result: with a uniform prior, **every** value of $y$ between 0 and $n$ is equally probable a priori.) For $n=10,\ y=7$: $p(y\mid H_0)=120/1024=0.1172$ and $p(y\mid H_1)=1/11=0.0909$. So $\mathrm{BF}_{10}=0.0909/0.1172=0.776$: the data are **slightly more probable under $H_0$** than under $H_1$. Seven successes out of ten are not enough to give up on the fair coin! The two-sided frequentist p-value is 0.34: the same message. Applied to three cases (uniform prior under $H_1$, prior probabilities 50/50):

| case | frequency | p-value (two-sided) | $\mathrm{BF}_{10}$ | $P(H_1\mid\text{data})$ |
|---|---:|---:|---:|---:|
| 7 repurchases out of 10 | 0.7000 | 0.34 | 0.776 | 0.437 |
| offer: 578 out of 1,015 | 0.5695 | $1.1\times10^{-5}$ | 720 | 0.999 |
| 50,400 out of 100,000 | 0.5040 | 0.012 | 0.0972 | 0.089 |


Three cases, three lessons. (1) *Few data*: the Bayes factor of 0.78 and the p-value of 0.34 agree: we cannot conclude. (2) *Lots of data and a large gap* (578 out of 1,015): both approaches firmly reject $H_0$. (3) The last case is **Lindley's paradox**: with 100,000 observations and a frequency of 50.4%, the frequentist p-value is small (0.012: "significant at the 5% level", even at 2%), whereas the Bayes factor ($0.097$) **favors $H_0$ by a factor of 10**: a gap of 0.4 points is ridiculous compared with what hypothesis $H_1$ predicts (it spreads its probability over the whole interval $[0,1]$). The p-value lets itself be impressed by the sample size; the Bayes factor penalizes the hypothesis that needlessly "dilutes" its probability. This is also the **weak point** of the Bayes factor: it **depends strongly on the prior** (here, the uniform spread under $H_1$). A prior more concentrated around 0.5 would give a different result.

> ⚠️ **Caution.** The Bayes factor is very sensitive to the choice of the prior on the parameters. It is hard to compute for complex models (an integral in high dimension). Many Bayesian practitioners prefer predictive tools such as the WAIC below.

**The WAIC: judging a model by its predictions.** The idea: a good model is one that **predicts new data well**. The **WAIC** (*widely applicable information criterion*) estimates out-of-sample predictive quality from the posterior draws alone:
$$\mathrm{lppd}=\sum_{i=1}^n\log\!\Big(\frac1S\sum_{s=1}^S p(y_i\mid\theta^{(s)})\Big),\qquad p_{\mathrm{WAIC}}=\sum_{i=1}^n\mathrm{Var}_s\big[\log p(y_i\mid\theta^{(s)})\big],$$

$$\mathrm{WAIC}=-2\,(\mathrm{lppd}-p_{\mathrm{WAIC}}).$$
The first term measures the fit to the data (the larger it is, the better the model fits); $p_{\mathrm{WAIC}}$ is the **effective number of parameters**, a penalty that punishes complexity (it is the Bayesian analogue of the AIC penalty, section 1.4). **The smaller the WAIC, the better the model.** Let us compare four models of repurchase, from the simplest to the most complete, all estimated with our MCMC (the criterion is computed from the posterior draws, with no additional fitting):

| model | parameters | $p_{\mathrm{WAIC}}$ | WAIC | AIC (maximum likelihood) |
|---|---:|---:|---:|---:|
| M0: constant | 1 | 1.00 | 2,773.9 | 2,773.9 |
| M1: + offer | 2 | 1.89 | 2,745.9 | 2,746.1 |
| M2: + channel | 4 | 4.26 | 2,732.1 | 2,731.6 |
| M3: + age | 5 | 4.95 | **2,720.8** | 2,720.8 |


The WAIC **decreases** as we add the offer, then the channel, then age. The $p_{\mathrm{WAIC}}$ is very close to the number of parameters (as it should be for a regular model with plenty of data), and the WAIC is almost equal to the AIC computed by maximum likelihood: with a diffuse prior and plenty of data, the two criteria tell the same story. The last lines compare the gains with their **uncertainty** (a WAIC on its own means nothing: only the **differences between models** matter, along with their standard errors). A difference is considered "clear" if it exceeds about two standard errors. Here, the offer brings a clear gain (27.9 ± 10.9, or 2.6 standard errors); the channel (13.8 ± 8.5) and age (11.4 ± 7.0) bring gains of about 1.6 standard errors: **plausible but not settled** by the WAIC alone. This does not contradict section 6.3.5, where the credible intervals of age and of the Social channel exclude 0: the WAIC answers the question "*does this coefficient improve the prediction of new customers?*", not "*is this coefficient different from zero?*".

**Sensitivity to the prior (6.1.6, done at last).** Let us finish with the promised sensitivity analysis: does the offer coefficient change if we modify the standard deviation $s$ of the prior? (Posterior mean and 95% credible interval; maximum likelihood gives 0.493.)

| $s$ | posterior mean of $\beta_{\text{offer}}$ | 95% interval |
|---:|---:|---|
| 0.5 | 0.476 | [0.291, 0.653] |
| 1.5 | 0.488 | [0.296, 0.672] |
| 2.5 | 0.492 | [0.314, 0.665] |
| 10 | 0.494 | [0.321, 0.658] |


The results are almost identical for the four priors (posterior mean from 0.476 to 0.494, versus 0.493 for maximum likelihood), including the very tight prior ($s=0.5$, which pulls the coefficient slightly toward 0) and the very wide one ($s=10$): **our conclusions do not depend on the prior**, because 2,000 observations are enough to dominate it. This is the comfortable situation described in 6.1.6, but it would not have happened with 20 customers.

### 6.4.5 The Bayesian workflow on one page

Here is the checklist that sums up this section. It is the Bayesian extension of the approach of volume I ("describe, draw, check").

1. **Write the model**: likelihood and prior. Say why.
2. **Check the prior** (6.4.3): does the prior predictive distribution produce plausible scenarios?
3. **Fit** with several dispersed chains (6.3), warm-up discarded.
4. **Diagnose the algorithm** (6.4.1): "hairy caterpillar" traces, $\widehat R<1.01$, an ESS of at least a few hundred for each parameter of interest. If it fails: change the step, reparametrize, run longer.
5. **Check the model** (6.4.2): replicated datasets comparable with the data on statistics that worry you. If it fails: enrich the model (as with the negative binomial).
6. **Analyze the sensitivity** (6.1.6): redo it with other reasonable priors; does the conclusion change?
7. **Compare** models if needed (WAIC, or the Bayes factor in full knowledge of its limits).
8. **Report**: the model, the priors, the diagnostics, the credible intervals, the limitations.

> ✅ **Key takeaways (6.4).**
> - Two independent risks: **the algorithm** has not converged, or **the model** is wrong. A diagnostic that passes proves nothing; a diagnostic that fails signals a problem.
> - **Convergence**: several dispersed chains, warm-up discarded, "hairy caterpillar" traces, $\widehat R<1.01$, sufficient ESS. A single chain trapped in one mode signals nothing: it is the comparison between chains that detects the problem.
> - **Posterior predictive check**: simulate replicated data with the fitted model and compare them with the data on targeted statistics. The Poisson model fails (overdispersion), the negative binomial passes.
> - **Prior predictive check**: examine what the prior implies. A badly chosen "vague" prior (standard deviation 10 on a logit) is anything but neutral.
> - **Bayes factor** (ratio of marginal likelihoods): an intuitive measure, but very sensitive to the prior (Lindley's paradox). **WAIC**: predictive quality estimated from the draws; compare models by their **differences** and the standard errors of those differences.
> - A posterior is only valid **conditionally on the model**: checking the model is a step in its own right, never optional.

> 📒 **Practice.** Workbook, chapter 6: application 6.4, exercises 6.10 to 6.12.


## 6.5 ➕ Going further: extreme value theory

> 🧭 **Optional section.** It assumes only chapter 2 of volume I (distributions, distribution function, law of large numbers) and maximum likelihood from chapter 3. You can read it independently of sections 6.1 to 6.4. It does carry on in their spirit, though: **simulate** to understand, and **check** against a known truth.

> 💡 **Intuition.** Most of statistics is about the **center** of a distribution: the mean, the median, the standard deviation. But some decisions are made in the **tails**: "*what is the longest delivery delay I risk once a year? once every ten years?*", "*what is the largest order I should plan for?*", "*what flood level must a dike withstand?*". These are **rare** events, which often have never been observed. And **the tail of a distribution is not well described by its center**: fitting a normal distribution to data and extrapolating its tail is one of the most expensive mistakes in the history of risk management. Extreme value theory provides models that are **made for the tail**.

### 6.5.1 The problem: the tail of a normal distribution is misleading

Here is a simple example to fix ideas. The owner tracks the **delivery time** of every parcel (in days). She wants to know which delay is "so long that you see it only once in ten years". She has only ten years of data: the event she is looking for is, at best, **at the edge of what she has observed**, and often beyond it. She therefore has to **extrapolate** outside the data, and the shape of the tail decides the result.

**Three tail behaviors.**

| Type of tail | The probability of exceeding $x$ decreases like… | Examples | Index $\xi$ |
|---|---|---|---|
| **Light, bounded** | zero beyond a finite maximum | physical maximum of a travel time | $\xi<0$ (Weibull) |
| **Exponential** | $e^{-x}$: very fast (or even faster) | normal, exponential, gamma distributions | $\xi=0$ (Gumbel) |
| **Heavy** | $x^{-1/\xi}$: slowly, like a power | logistics delays, insurance losses, floods, amounts | $\xi>0$ (Fréchet) |

With a heavy tail, **enormous** values occur far more often than the normal distribution would lead you to imagine. The index $\xi$ (the "tail index" or *shape*) is the key parameter of the theory.

### 6.5.2 The fundamental theorem: the distribution of the maximum

Let $X_1,\dots,X_n$ be independent with the same distribution, and let $M_n=\max(X_1,\dots,X_n)$. What is its distribution? Easy: $P(M_n\le x)=F(x)^n$, where $F$ is the distribution function of each $X_i$. But this depends on $F$ and tends to 0 or 1. We are looking for a **limiting** distribution after normalization.

> 📐 **Worked by hand (exponential distributions).** Let $X_i\sim\mathrm{Exp}(1)$, with distribution function $F(x)=1-e^{-x}$. Normalize the maximum by shifting it by $\ln n$: for every real $x$,
> $$P\bigl(M_n-\ln n\le x\bigr)=F(x+\ln n)^n=\left(1-\frac{e^{-x}}{n}\right)^{n}\ \xrightarrow[n\to\infty]{}\ \exp\!\left(-e^{-x}\right),$$
> because $(1-a/n)^n\to e^{-a}$. The limiting distribution, with distribution function $\exp(-e^{-x})$, is called the **Gumbel** distribution. We have just proved that the maximum of $n$ exponentials, shifted by $\ln n$, approximately follows a Gumbel distribution.

> 📐 **Fisher-Tippett-Gnedenko theorem (stated without proof).** If, after a change of scale $M_n\mapsto(M_n-b_n)/a_n$, the maximum converges in distribution to a nondegenerate distribution, then this limit must have the **GEV** form (*Generalized Extreme Value*):
> $$G(z)=\exp\left\{-\left[1+\xi\,\frac{z-\mu}{\sigma}\right]^{-1/\xi}\right\},\qquad 1+\xi\frac{z-\mu}\sigma>0,$$
> with three parameters: **location** $\mu$, **scale** $\sigma>0$, **shape** $\xi$ (the case $\xi=0$ is read as the limit $\exp\{-e^{-(z-\mu)/\sigma}\}$, the Gumbel distribution).

In other words, just as there is a central limit theorem for means (volume I, section 2.4), there is a **universal result for maxima**: whatever the original distribution (or almost), the maximum of a large number of values follows a GEV distribution. Let us check it by simulation on the exponential example: we draw the maximum of 1,000 exponential variables 20,000 times, shift it by $\ln 1000\approx6.908$, and compare it with the Gumbel distribution.

| $x$ | $-1$ | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|---:|
| Simulated $P(M_n-\ln n\le x)$ | 0.0650 | 0.3685 | 0.6922 | 0.8711 | 0.9496 |
| Gumbel $\exp(-e^{-x})$ | 0.0660 | 0.3679 | 0.6922 | 0.8734 | 0.9514 |


The Gumbel distribution fits almost perfectly (Kolmogorov-Smirnov statistic: 0.0044). For **another type of tail**, the result is different: the maximum of heavy-tailed variables (Pareto distribution) converges to a Fréchet distribution, with $\xi>0$. The type of the limiting distribution is dictated by the **tail** of the original distribution: this is precisely why we can model a maximum without knowing the distribution of the observations.

### 6.5.3 The data: simulated delivery delays with a heavy tail

So that we can **compare with the truth**, we simulate a dataset of parcels (this really is a **simulation**, with seed 671; these are not real data). Ten years (2016-2025) of deliveries: about 3 parcels per day on average (Poisson distribution), each with a delivery time in days that follows a **generalized Pareto** distribution shifted by 1 day (the minimum time):
$$P(\text{time}>x)=\Bigl(1+\xi\,\frac{x-1}{\sigma}\Bigr)^{-1/\xi},\qquad x\ge1,$$
with $\xi=0.25$ (a moderately heavy tail: the variance is finite, but the fourth moment is not) and $\sigma=1.5$ days. We will keep these values **hidden** from our calculations: we will use them at the end to judge the estimates. The resulting dataset has 10,981 parcels over 3,652 days (3.01 per day on average); the mean delivery time is 3.04 days (standard deviation 2.89), the median 2.14, the maximum 56.32.


The median is about 2 days, but the tail is long: 13% of the parcels take more than 5 days, 2.7% more than 10 days, and 0.37% (about one parcel in 270) more than 20 days. The longest delay of the decade is 56 days. Let us see how the shape of this tail can be read in the data, and then how to extrapolate.

### 6.5.4 First approach: block maxima

We cut the ten years into **blocks** (here, the months) and keep the **longest delay of each month**, which gives 120 maxima. By the theorem of section 6.5.2, these maxima approximately follow a GEV distribution, whose parameters we estimate by **maximum likelihood** (volume I, section 3.2). (Careful: `scipy` parameterizes the GEV with $c=-\xi$, the opposite sign to the convention of this book.)


The 120 monthly maxima range from 7.68 to 56.32 days (median 15.54). The maximum likelihood fit gives $\hat\mu=13.741$, $\hat\sigma=4.772$ and $\hat\xi=0.324$, with a bootstrap confidence interval for $\xi$ (300 resamples of the 120 maxima) of [0.213, 0.459] (standard deviation 0.066).

The estimate of $\xi$ is positive, which points to a heavy tail, but its **uncertainty interval is wide**: with only 120 maxima, the shape of the tail is hard to pin down. This is the major feature of extreme value theory: **by construction, you have very little data** (extremes are rare), and so the uncertainty is large.

**Return levels.** The quantity the owner really wants is the **return level** $z_T$: the value exceeded on average **once every $T$ periods** (here, $T$ months). In other words, the value such that $P(\text{monthly max}>z_T)=1/T$, that is, $G(z_T)=1-1/T$. Solving this equation with the GEV form gives
$$z_T=\mu-\frac\sigma\xi\Bigl[1-\bigl(-\ln(1-1/T)\bigr)^{-\xi}\Bigr].$$
(*Proof*: $G(z)=1-1/T\iff\bigl[1+\xi\frac{z-\mu}\sigma\bigr]^{-1/\xi}=-\ln(1-1/T)$, because $\exp(-y)=1-1/T\iff y=-\ln(1-1/T)$; raise to the power $-\xi$ and isolate $z$.) A **10-year** return level means $T=120$ months; a **100-year** one, $T=1{,}200$ months.

To show the danger of the normal distribution, we compare three calculations: (i) the fitted GEV; (ii) a **normal** distribution fitted to the same 120 maxima; (iii) the **truth**. We can compute the truth because we know the generator: the monthly maximum of a number of parcels with mean $\lambda_m=3\times30.4375$ follows exactly a GEV with parameters $\xi=\xi_0$, $\sigma=\sigma_0\lambda_m^{\xi_0}$ and $\mu=1+\sigma_0(\lambda_m^{\xi_0}-1)/\xi_0$, that is, $\mu=13.547$, $\sigma=4.637$, $\xi=0.25$. The return levels, in days, are:

| return period | truth | fitted GEV | bootstrap interval of the GEV | fitted normal |
|---|---:|---:|---|---:|
| 1 year | 29.1 | 31.5 | [27, 37] | 31.5 |
| 10 years | 56.3 | 68.5 | [51, 101] | 41.1 |
| 100 years | 104.2 | 145.8 | [89, 289] | 48.2 |


The table delivers the central message. At 1 year, both fits give the same value (31.5 days, for a truth of 29.1): we are **inside** the range of the data. But at 10 years and then at 100 years, **the normal distribution collapses**: it predicts 41 and then 48 days, when the truth is 56 and then 104 days. At 100 years it is off by more than half, and in the **reassuring** direction. The GEV errs on the high side instead: 68.5 days at 10 years (truth 56) and 146 at 100 years (truth 104), because its $\hat\xi=0.32$ is a little above the true $0.25$ (a small error on $\xi$ is amplified by extrapolation). But **its confidence interval contains the truth** ([51, 101] at 10 years, [89, 289] at 100 years), and it is **very wide** at 100 years: this is honest, because we are extrapolating to ten times the length of the data. Remember: the normal distribution does not just produce errors, it produces **reassuring** errors, and **without warning** (an interval computed with this model would stay narrow, very far from the truth).


![Left: return levels estimated from the 120 monthly maxima of (simulated) delivery delays. The fitted normal distribution (orange) strongly underestimates the return levels of long periods, while the GEV (blue) keeps the right order of magnitude, with a slight tendency to overestimate and a confidence interval that contains the truth (black dashes). Right: the mean excess of the delays above a threshold, as a function of the threshold; a roughly linear relationship points to a GPD-type tail.](figures/ch06-extremes-return-levels.png)

### 6.5.5 Second approach: excesses over a threshold (POT)

Keeping a single maximum per month **throws away** a lot of information: the second longest delay of one month may be longer than the maximum of another. The **POT** approach (*peaks over threshold*) uses **all the values that exceed a high threshold $u$**.

> 📐 **Pickands-Balkema-de Haan theorem (stated without proof).** For a high enough threshold $u$, the distribution of the **excesses** $X-u$ given $X>u$ is approximately a **generalized Pareto** distribution (GPD):
> $$P(X-u>y\mid X>u)\approx\Bigl(1+\xi\,\frac y{\sigma_u}\Bigr)^{-1/\xi},\qquad y>0,$$
> **with the same index $\xi$ as the GEV of the maxima** (the scale parameter $\sigma_u$ depends on the threshold).

A threshold that is too low makes the GPD approximation wrong (bias); one that is too high leaves too few points (variance). This is the usual tradeoff. Two tools guide the choice (here the threshold goes from the 80th to the 98th percentile):

- the **mean excess plot** (*mean residual life plot*, right panel above): for a GPD, the mean excess above $u$ equals $\dfrac{\sigma_u}{1-\xi}$ and grows **linearly** with $u$. We choose the smallest threshold from which the curve is roughly a straight line;
- the **stability of $\hat\xi$**: estimate $\xi$ for several thresholds; beyond the right threshold, the estimate should settle down.


For six thresholds, we get:

| threshold percentile | threshold $u$ (days) | number of excesses | $\hat\xi$ | $\hat\sigma_u$ |
|---:|---:|---:|---:|---:|
| 80% | 4.02 | 2,196 | 0.273 | 2.237 |
| 90% | 5.69 | 1,098 | 0.252 | 2.795 |
| 93% | 6.76 | 769 | 0.265 | 2.990 |
| 95% | 7.73 | 549 | 0.239 | 3.440 |
| 97% | 9.62 | 330 | 0.301 | 3.550 |
| 98% | 11.16 | 220 | 0.289 | 4.073 |

The estimate of $\xi$ stays between 0.24 and 0.30 for every reasonable threshold (the true value is 0.25): a threshold at the 95th percentile, which leaves about 550 excesses, is a good compromise. Now let us estimate the return level. If $\zeta_u=P(X>u)$ is the probability of exceeding the threshold, the distribution of $X$ above $u$ is $P(X>x)=\zeta_u\bigl(1+\xi(x-u)/\sigma_u\bigr)^{-1/\xi}$. The level $x_m$ exceeded **on average once every $m$ parcels** satisfies $P(X>x_m)=1/m$, hence
$$x_m=u+\frac{\sigma_u}{\xi}\Bigl[(m\,\zeta_u)^{\xi}-1\Bigr].$$
A return period of 10 years corresponds to $m=$ the number of parcels in 10 years (about 11,000), and 100 years to ten times more. With the threshold at the 95th percentile ($u=7.73$ days, 549 excesses, or 5.0% of the parcels), we get $\hat\xi=0.239$ (bootstrap interval [0.148, 0.330]) and $\hat\sigma_u=3.440$, hence the return levels:

| return period | truth | POT (GPD) | bootstrap interval of the POT |
|---|---:|---:|---|
| 1 year | 29.5 | 30.8 | [27, 35] |
| 10 years | 56.4 | 58.3 | [45, 73] |
| 100 years | 104.2 | 105.9 | [71, 159] |


The POT method gives estimates very close to the truth (58 days at 10 years for a truth of 56; 106 at 100 years for 104) and **narrower** uncertainty intervals than block maxima (at 100 years: [71, 159] versus [89, 289]), because it uses 549 values instead of 120. The interval for $\xi$ is narrower too ([0.15, 0.33] versus [0.21, 0.46]). A remark on the two "truth" columns: they barely differ (56.3 versus 56.4 at 10 years), because they measure two neighboring things. The first is the level that the *monthly maximum* exceeds once every 120 months; the second is the level that an *individual parcel* exceeds once every 11,000 parcels or so. For a long return period, these two notions are almost identical.

> ⚠️ **The traps of extrapolation.**
> 1. **The threshold**: always examine how sensitive the result is to its choice. A conclusion that changes radically with the threshold is not reliable.
> 2. **Independence**: the theorems assume (roughly) independent observations. **Clustered** extremes (a storm that gives ten extreme days in a row) must be "declustered": keep only the largest value of each cluster.
> 3. **Stationarity**: if the distribution changes over time (season, trend), yesterday's return levels are no longer valid tomorrow. You can let $\mu$ or $\sigma$ depend on time (trend, covariates).
> 4. **Extrapolation is still extrapolation**: a 100-year return level estimated from 10 years of data is a **projection**, with enormous uncertainty. The interval, much more than the point estimate, is the result to communicate.
> 5. **The moments**: for $\xi\ge1/2$ the variance is infinite; for $\xi\ge1$ so is the mean. The usual summaries then become misleading, and "the average delay" no longer has a stable statistical meaning.

> 💡 **Link with the Bayesian approach.** When data are scarce, extremes lend themselves very well to the Bayesian approach: an informative prior on $\xi$ ("the tails of logistics delays typically have $0<\xi<0.5$") stabilizes the estimate, and Monte Carlo (6.2) directly provides a **posterior distribution of the return levels**. This approach is common in hydrology.

> ✅ **Key takeaways (6.5).**
> - **Risk** decisions depend on the **tail** of the distribution, and the normal distribution paints a **dangerously optimistic** picture of it.
> - **Fisher-Tippett-Gnedenko theorem**: the (normalized) maximum of $n$ observations follows a **GEV** distribution, with location $\mu$, scale $\sigma$ and shape $\xi$; $\xi>0$ signals a heavy tail.
> - **Two approaches**: block maxima (GEV) or excesses over a threshold (**POT**, generalized Pareto distribution). POT uses more data; it requires you to choose a threshold.
> - The **return level** $z_T$ is the value exceeded on average once every $T$ periods; it is estimated by an explicit formula in the parameters.
> - **The uncertainty is large by construction**: always give an interval (bootstrap, profile likelihood, or Bayesian posterior).

> 📒 **Practice.** Workbook, chapter 6: application 6.5, exercise 6.13.


## 6.6 ➕ Going further: copulas and modeling dependence

> 🧭 **Optional section.** It assumes joint distributions and correlation (volume I, chapter 2), simulation by inversion (6.2.4) and, for the end, maximum likelihood estimation. It does not depend on sections 6.3 to 6.5.

> 💡 **Intuition.** Two carriers deliver the shop's parcels. Each has its own delays, sometimes very long ones. But the real risk for the owner is not that *one* carrier has a bad day: it is that **both have a very bad day at the same time** (a strike, a storm, the eve of a holiday), because then she has no fallback left. This risk does not depend only on the distribution of each carrier (the "marginal distributions"), but on how they are **linked**: on the **dependence structure**. Correlation does not sum it up: two pairs of variables can have the same correlation and opposite behavior in the extremes. A **copula** isolates this dependence structure, separately from the marginals, and lets you model it.

### 6.6.1 Correlation does not tell the whole story

Recall (volume I, section 3.1.7) that Pearson's correlation coefficient measures only **linear** dependence, and that it is sensitive to the marginals. **Rank** measures are often preferred, because they do not change when you apply an increasing transformation to one of the variables:

- **Kendall's tau** $\tau$: the probability that two observations are "concordant" (one of them is larger on both variables) minus the probability that they are "discordant";
- **Spearman's rho**: the Pearson correlation of the **ranks**.

*Worked by hand.* Four customers, given as pairs (order value, number of orders): $(10,1)$, $(20,3)$, $(30,2)$ and $(40,4)$. There are $\binom42=6$ pairs. Concordant pairs (both variables move in the same direction): $\{1,2\},\{1,3\},\{1,4\},\{2,4\},\{3,4\}$, so 5. Discordant pair: $\{2,3\}$ (the order value goes up from 20 to 30 but the orders go from 3 to 2), so 1. Hence $\tau=(5-1)/6=0.667$. Spearman's rho for these four customers is 0.8. And if you replace the order values by their logarithm and the numbers of orders by their square (two increasing transformations), tau stays exactly $0.667$, while the Pearson correlation goes from 0.8 to 0.7592.


Kendall's tau is unchanged by any increasing transformation of the variables; the Pearson correlation does change. **What does not move when you transform the marginals is precisely the dependence structure.** The copula is the mathematical object that captures it.

### 6.6.2 Sklar's theorem

> 📐 **The principle: the probability integral transform.** If $X$ has a continuous distribution function $F$, then $U=F(X)$ follows the uniform distribution on $[0,1]$.
>
> *Proof.* For $u\in[0,1]$, $P(F(X)\le u)=P(X\le F^{-1}(u))=F(F^{-1}(u))=u$. This is the converse of the inversion theorem of 6.2.4. $\square$

Going from $X$ to $U=F(X)$ erases the marginal (every continuous variable becomes uniform) but **keeps the rank**, and therefore the dependence.

> 📐 **Definition.** A **copula** is the joint distribution function of a pair $(U,V)$ whose two marginals are uniform on $[0,1]$: $C(u,v)=P(U\le u,\,V\le v)$.
>
> **Sklar's theorem.** For every pair $(X,Y)$ with joint distribution function $H$ and marginals $F,G$, there is a copula $C$ such that
> $$H(x,y)=C\bigl(F(x),\,G(y)\bigr),$$
> unique if $F$ and $G$ are continuous. Conversely, any copula $C$ combined with any marginals $F,G$ defines a joint distribution.

The theorem splits the statement "joint distribution" in two: **(1) the marginals** (how each variable behaves on its own) and **(2) the copula** (the dependence). You can model the two **separately**, then put them together. This is what makes the tool so convenient: you choose a realistic marginal for each variable (for example, a generalized Pareto distribution for delays, as in 6.5) and a copula to link them.

**Three reference copulas (and the Fréchet bounds).** *Independence*: $C(u,v)=uv$. *Perfect positive dependence* (comonotonicity: $V=U$): $C(u,v)=\min(u,v)$. *Perfect negative dependence* ($V=1-U$): $C(u,v)=\max(u+v-1,\,0)$. Every copula is squeezed between the last two: $\max(u+v-1,0)\le C(u,v)\le\min(u,v)$.

### 6.6.3 The Gaussian copula

The idea: take the bivariate normal pair, **erase its normal marginals** (by turning them into uniforms), **keep its dependence**. Let $(Z_1,Z_2)$ be standard normal with correlation $\rho$, and let $\Phi$ be the distribution function of $\mathcal N(0,1)$. Then $(U,V)=(\Phi(Z_1),\Phi(Z_2))$ has uniform marginals; its distribution function is the **Gaussian copula**
$$C_\rho(u,v)=\Phi_2\bigl(\Phi^{-1}(u),\Phi^{-1}(v);\,\rho\bigr).$$
To simulate a pair $(X,Y)$ with marginals $F$ and $G$ and Gaussian dependence: draw $(Z_1,Z_2)$, set $U_i=\Phi(Z_i)$, then $X=F^{-1}(U_1)$ and $Y=G^{-1}(U_2)$ (**inversion**, 6.2.4). Kendall's tau for a Gaussian copula is
$$\tau=\frac2\pi\arcsin\rho\qquad\Longleftrightarrow\qquad\rho=\sin\!\left(\frac{\pi\tau}2\right)\quad(\text{stated without proof}).$$

The Gaussian copula is simple and very widely used, but it has a major flaw: it has **no tail dependence**. When $\rho<1$, the probability that one variable is extreme *given that the other one is* tends to 0 as you go further into the tail. In a nutshell: a Gaussian model assumes that "when things go very badly, they go very badly *separately*".

### 6.6.4 The Clayton copula: dependence in the tails

The **Clayton copula** with parameter $\theta>0$ is
$$C_\theta(u,v)=\bigl(u^{-\theta}+v^{-\theta}-1\bigr)^{-1/\theta}.$$
It satisfies $\tau=\dfrac{\theta}{\theta+2}$ (stated without proof): $\theta\to0$ gives independence, $\theta\to\infty$ perfect dependence. Its special feature is **lower tail dependence**: $\lambda_L=\lim_{q\to0}P(V\le q\mid U\le q)=2^{-1/\theta}>0$. When one of the variables is very small, the other is very small too with a non-negligible probability, even in the far extreme.

> 📐 **How do you simulate it? The Marshall-Olkin algorithm.** Let $V\sim\mathrm{Gamma}(1/\theta,\,\text{rate }1)$ and let $E_1,E_2\sim\mathrm{Exp}(1)$ be independent of $V$ and of each other. Then
> $$U_i=\Bigl(1+\frac{E_i}{V}\Bigr)^{-1/\theta},\quad i=1,2,$$
> is a pair that follows the Clayton copula.
>
> *Proof.* Set $\psi(t)=(1+t)^{-1/\theta}$. This is the Laplace transform of the $\mathrm{Gamma}(1/\theta,1)$ distribution: $\mathbb E[e^{-tV}]=\psi(t)$. Its inverse is $\psi^{-1}(u)=u^{-\theta}-1$. We have $U_i=\psi(E_i/V)$ and $\psi$ is decreasing, so $U_i\le u\iff E_i\ge V\,\psi^{-1}(u)$, and therefore, **given $V$**, $P(U_i\le u\mid V)=\exp(-V\psi^{-1}(u))$. Since the $E_i$ are independent given $V$,
> $$P(U_1\le u_1,U_2\le u_2)=\mathbb E\Bigl[e^{-V\psi^{-1}(u_1)}\,e^{-V\psi^{-1}(u_2)}\Bigr]=\psi\bigl(\psi^{-1}(u_1)+\psi^{-1}(u_2)\bigr)$$
>
> $$=\bigl(u_1^{-\theta}+u_2^{-\theta}-1\bigr)^{-1/\theta}.\ \square$$
> (The factor $V$ is a "common factor": when $V$ is small, both $U_i$ are small **together**. This is exactly the idea of an event that hits both carriers at once.)

To get dependence in the **upper** tail (both variables are large together), we **flip** the copula: if $(U,V)$ follows Clayton, then $(1-U,\,1-V)$ follows the **flipped Clayton copula** (or "survival" Clayton copula), with upper tail dependence $\lambda_U=2^{-1/\theta}$.

### 6.6.5 Two copulas, same tau, opposite behavior in the extremes

Let us fix $\tau=0.5$ (a moderately strong dependence). Then $\rho=\sin(\pi/4)=0.7071$ for the Gaussian copula and $\theta=2\tau/(1-\tau)=2$ for Clayton. We simulate 200,000 pairs from each. The first generator is the very definition of the Gaussian copula (take correlated normals, pass them through $\Phi$); the second is the Marshall-Olkin algorithm above (a common gamma factor $V$, two exponentials):


```python
def sim_gauss(rho, n, rng):
    z = rng.multivariate_normal([0, 0], [[1, rho], [rho, 1]], n)
    return norm.cdf(z)

def sim_clayton(theta, n, rng):
    v = rng.gamma(1 / theta, 1.0, n)                      # common factor
    e = rng.exponential(size=(n, 2))
    return (1 + e / v[:, None]) ** (-1 / theta)
```


We compare the probability that both variables are simultaneously among the **smallest** 1%, 5% or 10% with the exact formula (the simulated Kendall's tau is 0.500 for the Gaussian and 0.506 for Clayton; $\lambda_L=2^{-1/\theta}=0.707$ for Clayton, 0 for the Gaussian):

| $q$ | independence $q^2$ | Gaussian: exact | Gaussian: simulated | Clayton: exact | Clayton: simulated | Clayton / Gaussian |
|---:|---:|---:|---:|---:|---:|---:|
| 0.10 | 0.01000 | 0.04739 | 0.04682 | 0.07089 | 0.07184 | 1.50 |
| 0.05 | 0.00250 | 0.01992 | 0.01959 | 0.03538 | 0.03565 | 1.78 |
| 0.01 | 0.00010 | 0.00273 | 0.00281 | 0.00707 | 0.00681 | 2.59 |

The exact formulas and the simulations agree. How to read it: with the **same tau** of 0.5, the probability that both variables are *simultaneously* among the smallest 1% is 0.71% with Clayton versus 0.27% with the Gaussian, that is, **2.6 times more** (last column), and the ratio **grows as the event becomes rarer** (1.5 at 10%, 1.8 at 5%, 2.6 at 1%). For reference, under independence this probability would be 0.01%. Here is the picture of the two point clouds: same "average" dependence, very different tails.


![Two copulas with the same Kendall's tau (0.5), 2,500 points each, on the rank scale. Left: the Gaussian copula. Right: the Clayton copula, whose points gather in the lower left corner (both variables very small together). The red points are those with both coordinates below 5%.](figures/ch06-copulas-gauss-clayton.png)

> ⚠️ **The lesson of the 2008 crisis.** Before 2008, many financial products (the "CDOs") assessed the risk that many borrowers would default at the same time with a **Gaussian copula**, calibrated on correlations. During the crisis, defaults happened **together** (tail dependence) far more often than the model predicted. The choice of the copula is not a technical detail: it is an assumption about dependence **in the extremes**, precisely where the data are scarcest.

### 6.6.6 Estimating a copula from data

The standard ("semiparametric") procedure:

1. turn each variable into **pseudo-observations** $\hat U_i=\mathrm{rank}(X_i)/(n+1)$ (an estimate of $F(X_i)$ from the rank, which erases the marginal without modeling it);
2. estimate the parameter of the copula, either by **inverting Kendall's tau** (compute $\hat\tau$, then solve $\tau(\theta)=\hat\tau$: $\hat\rho=\sin(\pi\hat\tau/2)$, $\hat\theta=2\hat\tau/(1-\hat\tau)$), or by **maximum likelihood** on the pseudo-observations;
3. **choose** between families with the likelihood (as in 1.4, the AIC counts the parameters; here one one-parameter family faces another, so comparing the log-likelihoods directly is enough).

The likelihood uses the **copula density** $c(u,v)=\partial^2C/\partial u\,\partial v$. For Clayton, it is
$$c_\theta(u,v)=(1+\theta)(uv)^{-\theta-1}(u^{-\theta}+v^{-\theta}-1)^{-2-1/\theta};$$
for the Gaussian, with $x=\Phi^{-1}(u)$ and $y=\Phi^{-1}(v)$, it is
$$c_\rho(u,v)=\dfrac1{\sqrt{1-\rho^2}}\exp\!\Bigl(-\dfrac{\rho^2(x^2+y^2)-2\rho xy}{2(1-\rho^2)}\Bigr).$$
Before tackling a concrete case, let us **test the procedure on simulated data whose copula we know**: we simulate 500 Gaussian pairs, then 500 Clayton pairs (with arbitrary marginals, exponential and log-normal: the ranks erase them), and we ask the procedure to find the right copula:

| data | $\hat\tau$ | $\hat\rho$ | $\hat\theta$ (inversion) | $\hat\theta$ (max. likelihood) | Gaussian log-likelihood | Clayton log-likelihood |
|---|---:|---:|---:|---:|---:|---:|
| Gaussian ($\rho=0.71$) | 0.452 | 0.652 | 1.65 | 1.08 | **137.0** | 85.6 |
| Clayton ($\theta=2$) | 0.564 | 0.774 | 2.58 | 2.34 | 203.4 | **251.5** |


In each case, the family that generated the data gets the **largest log-likelihood**, computed here at the parameters obtained by inverting tau (137.0 versus 85.6 for the Gaussian data; 251.5 versus 203.4 for the Clayton data): the procedure can tell them apart. For the Clayton data, the two estimates of $\theta$ (2.58 by inverting tau, 2.34 by maximum likelihood) are close to the true $\theta=2$, up to sampling error (this sample of 500 points has an empirical tau of 0.56 instead of 0.50). Notice that with the wrong family (Clayton fitted to Gaussian data) the two ways of estimating $\theta$ diverge (1.65 versus 1.08): this is a sign of misspecification. (With 500 points, the difference in log-likelihood is clear; with 50, it would not be.)

### 6.6.7 Two case studies

**A case of weak dependence.** In the file `customers.csv`, are the average order value and the number of orders per year of the buyers linked? Are the customers who buy often also the ones who spend more per order? The number of orders is an integer: many ties make the ranks ambiguous (the copula is not unique for discrete marginals). We **break the ties at random**, a simple and standard trick. Over the 1,740 buyers, Kendall's tau is 0.079 and Spearman's rho 0.118; the log-likelihood is 12.8 for the Gaussian and 3.4 for Clayton. The observed share of customers in the top decile of **both** variables at once is 0.0121, versus 0.0100 under independence and 0.0142 under the fitted Gaussian copula.


The dependence is **real but weak** (Kendall's tau of 0.079): the Gaussian copula predicts 1.42% of customers in the top decile of both variables at once, versus 1.00% under independence; the observed frequency (1.21%, or 21 customers out of 1,740) lies between the two, and such a small count cannot settle the matter. Nothing alarming and nothing to exploit: knowing when a dependence is **negligible** is just as important. (In the data generator, the taste for the products, a latent factor, slightly influences both variables.)

**The real problem: two carriers at the same time.** Back to our worry. For 1,500 days, the owner has been recording the average delays of her two carriers (simulated here; seed 683). Carrier A has delays (in days) with a generalized Pareto marginal shifted by 1, $\xi=0.25$, $\sigma=1.5$; carrier B has $\xi=0.20$, $\sigma=2$. **The true dependence** (which the owner does not know) is a **flipped** Clayton copula with $\theta=1.5$: the two carriers are **very late simultaneously** far more often than a Gaussian dependence would suggest. She fits both families and computes the probability that *on the same day* both delays exceed their own 99th percentile. Over the 1,500 simulated days, the mean delays are 2.94 days for A and 3.39 for B (maxima: 23.1 and 31.4). The estimated Kendall's tau is 0.416, hence $\hat\rho=0.608$ for the Gaussian and $\hat\theta=1.42$ for Clayton; the log-likelihoods are 332.6 (Gaussian), 11.0 (Clayton, lower tail) and 431.7 (flipped Clayton, upper tail).


Comparing the log-likelihoods points unambiguously to the **flipped Clayton**, the right family: it beats the Gaussian by about a hundred units of log-likelihood (431.7 versus 332.6), while the "classic" Clayton (dependence in the lower tail, which is the wrong side) is by far the worst of the three (11.0). The resulting $\hat\theta=1.42$ is close to the true 1.5. Now for the calculation that matters, the probability that both delays exceed their 99th percentile on the same day, under each model (same marginals, only the copulas differ):

| model | probability | times more than independence | once every… (days) |
|---|---:|---:|---:|
| independence | 0.00010 | 1.0 | 10,000 |
| fitted Gaussian copula | 0.00193 | 19.3 | 518 |
| fitted flipped Clayton | 0.00615 | 61.5 | 163 |
| **truth** ($\theta=1.5$) | 0.00630 | 63.0 | 159 |
| observed over the 1,500 days | 0.00533 | 53.3 | 188 |


This is the central lesson of the section. With identical marginals and identical **overall** dependence (same tau), the fitted Gaussian copula predicts double extreme delays **3.3 times less often** than the truth: one day in 518 versus one day in 159. For the owner, this is the difference between "a day like that every 17 months" and "a day like that every 5 months". And compared with independence (one day in 10,000), the two dependence models announce a risk 19 to 62 times larger: ignoring the dependence would be far worse still. The fitted flipped Clayton (one day in 163) is almost on top of the truth (one day in 159). This calculation is essentially a **joint tail** calculation, and it depends only on the **copula**, not on the marginals (each threshold is a percentile of its own marginal). (Direct observation over 1,500 days contains only 8 such days, a frequency of 0.53%: the Clayton model predicted 9.2 of them, the Gaussian copula 2.9. Eight events are enough to cast doubt on the Gaussian copula, but too few to estimate the probability precisely, which illustrates why we **model** the dependence rather than only counting rare events.)

> ⚠️ **Limits.** (1) **Tail dependence is very hard to estimate**: it rests on the few extreme points. Choosing a family by its overall likelihood (which is dominated by the center of the data) is no guarantee about the tails. (2) One-parameter copulas have a rigid form of dependence; for **more than two variables**, people use "vines" (chains of two-variable copulas) and richer models. (3) The dependence can **change over time** (crisis periods have their own structure): a model estimated on a calm period says nothing about the crisis. (4) Copulas describe an **association**, not causation (chapter 7).

> ✅ **Key takeaways (6.6).**
> - Pearson's correlation captures only linear dependence; **Kendall's tau** and **Spearman's rho** are **rank** measures, invariant under increasing transformations.
> - **Sklar's theorem**: every joint distribution $=$ **marginals** $+$ a **copula** ($H=C(F,G)$). The two are modeled separately.
> - The copula is the joint distribution of the **normalized ranks** $U=F(X)$ (probability integral transform).
> - **Gaussian**: no tail dependence. **Clayton**: lower tail dependence ($\lambda_L=2^{-1/\theta}$); its **flipped** version gives upper tail dependence.
> - A copula is estimated on **pseudo-observations** (ranks divided by $n+1$), by inverting tau or by maximum likelihood; **validate the procedure on simulated data** whose copula is known.
> - **With the same tau, different copulas behave very differently in the extremes**: the probability of simultaneously rare events depends almost entirely on the copula. This is the main risk of a default (Gaussian) choice.

> 📒 **Practice.** Workbook, chapter 6: application 6.6, exercise 6.14.


## Chapter 6 summary

You can now:

- **reason like a Bayesian**: posterior $\propto$ likelihood $\times$ prior; use **conjugate distributions** (beta-binomial, gamma-Poisson, normal-normal) to get exact results by simple addition; read and interpret a **credible interval**; make statements such as "*the probability that the offer helps is…*";
- **choose and justify a prior**, measure its influence with a **sensitivity analysis**, and know that it fades away when data are plentiful (Bernstein-von Mises);
- **estimate by simulation** (Monte Carlo): an expectation, a probability, an integral; know the $1/\sqrt n$ rate; produce draws by **inversion** or **rejection**; use **importance sampling** for rare events, with its **ESS**, and **variance reduction techniques**;
- **simulate a non-conjugate posterior** with a Markov chain: **Metropolis-Hastings** (detailed balance, tuning the step, acceptance rate) and **Gibbs** (full conditional distributions), then compute *everything* (odds ratios, effects on probabilities, predictions) with simple averages;
- **check your models**: several dispersed chains, traces, $\widehat R$, ESS; **prior** and **posterior** predictive checks; comparison with the Bayes factor (and its limits: sensitivity to the prior, Lindley's paradox) and with WAIC;
- (optional) **model extremes** with the GEV distribution and excesses over a threshold (GPD), and estimate **return levels** with their uncertainty;
- (optional) **model dependence** with **copulas**, understand the difference between correlation and tail dependence, and why the choice of the copula decides the risk of **simultaneous disasters**.

The two threads running through this chapter are **uncertainty** (which you must quantify and carry through to the decision) and **checking** (a model, a prior or an algorithm is never taken at its word). These two ideas do not stop at Bayesian methods: they guide all the rest of the job.

> 📒 **Practice.** Workbook, chapter 6: applications 6.1 to 6.6 and exercises 6.1 to 6.14.

The next chapter, which is optional, tackles **causal inference**: how to go from "*two variables vary together*" to "*acting on one will change the other*", and what it takes for that inference to be legitimate. Sections 6.1 and 6.4 (priors, model checking) will be a valuable tool there.
