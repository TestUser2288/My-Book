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

```python hide
import numpy as np
import pandas as pd

weights = np.array([2.0, 5.0, 3.0])
pi = weights / weights.sum()
k = len(weights)

# Metropolis transition matrix (proposal: one of the two other states, probability 1/2)
P = np.zeros((k, k))
for i in range(k):
    for j in range(k):
        if i != j:
            P[i, j] = 0.5 * min(1.0, weights[j] / weights[i])
    P[i, i] = 1 - P[i].sum()
print("transition matrix P:\n", P.round(4))

balance = np.array([[pi[i] * P[i, j] - pi[j] * P[j, i] for j in range(k)] for i in range(k)])
print("\ndetailed balance: largest |pi_i P_ij - pi_j P_ji| =", np.abs(balance).max())

# stationary distribution by linear algebra: left eigenvector for the eigenvalue 1
eigenvalues, eigenvectors = np.linalg.eig(P.T)
stat = np.real(eigenvectors[:, np.argmin(np.abs(eigenvalues - 1))])
stat = stat / stat.sum()
print("stationary distribution (eigenvector):", stat.round(4), "| target pi:", pi)

# simulation of the chain, starting in state 1
rng = np.random.default_rng(630)
state, visits = 0, np.zeros(k)
n_steps = 100_000
for _ in range(n_steps):
    state = rng.choice(k, p=P[state])
    visits[state] += 1
print("observed frequencies over", n_steps, "steps:", (visits / n_steps).round(4))
```
<!--output-->
```text
transition matrix P:
 [[0.     0.5    0.5   ]
 [0.2    0.5    0.3   ]
 [0.3333 0.5    0.1667]]

detailed balance: largest |pi_i P_ij - pi_j P_ji| = 1.3877787807814457e-17
stationary distribution (eigenvector): [0.2 0.5 0.3] | target pi: [0.2 0.5 0.3]
observed frequencies over 100000 steps: [0.2009 0.5005 0.2986]
```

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

```python hide
def log_beta84(x):                                        # log of the UNNORMALIZED density of Beta(8, 4)
    return 7 * np.log(x) + 3 * np.log(1 - x) if 0 < x < 1 else -np.inf

rng = np.random.default_rng(631)
chain, rate = metropolis_1d(log_beta84, x0=0.5, n=20_000, step=0.2, rng=rng)
exact = stats.beta(8, 4)
kept = chain[1000:]                                       # throw away the first 1,000 points (warm-up)
print(f"acceptance rate: {rate:.3f}")
print(f"mean {kept.mean():.4f} (exact {exact.mean():.4f}) | standard deviation {kept.std():.4f} (exact {exact.std():.4f})")
print("5%, 50%, 95% quantiles:", np.percentile(kept, [5, 50, 95]).round(4), "| exact:", exact.ppf([0.05, 0.5, 0.95]).round(4))
print(f"Kolmogorov-Smirnov test against the exact distribution: statistic {stats.kstest(kept, exact.cdf).statistic:.4f}")
```
<!--output-->
```text
acceptance rate: 0.589
mean 0.6674 (exact 0.6667) | standard deviation 0.1334 (exact 0.1307)
5%, 50%, 95% quantiles: [0.4321 0.6779 0.8656] | exact: [0.4356 0.6762 0.8649]
Kolmogorov-Smirnov test against the exact distribution: statistic 0.0139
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

```python hide
def autocorr(x, max_lag):
    x = np.asarray(x, dtype=float) - np.mean(x)
    n = len(x)
    f = np.fft.rfft(x, 2 * n)                               # Fourier transform with zero padding
    ac = np.fft.irfft(f * np.conj(f))[:n]
    return (ac / ac[0])[: max_lag + 1]

def ess(x):
    rho = autocorr(x, max_lag=min(len(x) // 2, 1000))
    total = 0.0
    for r in rho[1:]:
        if r < 0:
            break
        total += r
    return len(x) / (1 + 2 * total)

rows = []
traces = {}
for step in (0.01, 0.05, 0.2, 0.5, 2.0, 10.0):
    rng = np.random.default_rng(632)
    ch, rate = metropolis_1d(log_beta84, x0=0.5, n=20_000, step=step, rng=rng)
    traces[step] = ch
    kept = ch[1000:]
    rows.append({"step": step, "acceptance rate": round(rate, 3), "ESS": round(ess(kept)),
                 "ESS / n": round(ess(kept) / len(kept), 3), "autocorr. lag 1": round(autocorr(kept, 1)[1], 3),
                 "mean": round(kept.mean(), 4)})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
 step  acceptance rate  ESS  ESS / n  autocorr. lag 1   mean
 0.01            0.970   25    0.001            0.997 0.6900
 0.05            0.876  444    0.023            0.944 0.6773
 0.20            0.594 3731    0.196            0.675 0.6662
 0.50            0.307 3593    0.189            0.686 0.6649
 2.00            0.083  870    0.046            0.909 0.6612
10.00            0.017  217    0.011            0.978 0.6751
```

We read: with a step of 0.01, the acceptance rate is close to 1 but the ESS is tiny (the chain hardly moves); with a step of 10, the acceptance rate collapses (only 1.7% of the proposals are accepted, the others almost always landing where the density is negligible) and the ESS is 217, seventeen times lower than at the optimum; the optimum lies around a step of 0.2 to 0.5 (an ESS of about 3,600 to 3,700, or 19 to 20% of $n$), with an acceptance rate of 30 to 60%. Note that **the acceptance rate alone is not enough to judge a setting**: it is 97% with the step of 0.01 (bad) and 59% with the step of 0.2 (good). The ESS is the real judge. Here are the corresponding traces (for steps 0.01, 0.2 and 10).

```python hide
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, AQUA, VIOLET, RED = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7", "#e34948"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e1e0d9", "grid.linewidth": 0.6, "axes.facecolor": "#fcfcfb",
                     "figure.facecolor": "#fcfcfb", "savefig.facecolor": "#fcfcfb",
                     "legend.frameon": False, "font.size": 10})

fig, axes = plt.subplots(3, 1, figsize=(8.6, 6.6), sharex=True)
for ax, (step, color, label) in zip(axes, [(0.01, ORANGE, "step too small (0.01)"), (0.2, BLUE, "good step (0.2)"), (10.0, VIOLET, "step too large (10)")]):
    ch = traces[step][:600]
    ax.plot(ch, color=color, lw=0.9)
    ax.set_ylim(0, 1)
    ax.set_ylabel(r"$\theta$")
    ax.set_title(label, loc="left", color=color, fontsize=10)
axes[-1].set_xlabel("iteration (the first 600)")
plt.tight_layout()
plt.savefig("figures/ch06-mh-step.png", dpi=200, bbox_inches="tight")
plt.close()
```

![Three traces of the Metropolis random walk for the Beta(8, 4) distribution, with three different steps. Step too small: the chain crawls slowly. Good step: the chain explores the whole high-density region. Step too large: the chain stays stuck on plateaus for long stretches.](figures/ch06-mh-step.png)

> 💡 **Reading a trace.** A good trace looks like a **"hairy caterpillar"**: a cloud of points oscillating irregularly around a central value, with no trend. A **crawling** trace (step too small) looks like a smooth curve that drifts slowly; a trace with **plateaus** (step too large) has long flat segments (the chain stays stuck on its refusals). We will see in 6.4 how to make this impression objective.

> 📐 **Rules of thumb.** In dimension 1, an acceptance rate of about 44% is optimal for a target close to normal; in high dimension, theoretical results (Roberts, Gelman and Gilks, 1997) give an optimal rate of about **23%**, obtained with a Gaussian proposal of covariance $\dfrac{2.38^2}{d}\,\hat\Sigma$, where $d$ is the dimension and $\hat\Sigma$ an estimate of the covariance of the target distribution. We will use this rule for the logistic regression.

### 6.3.5 A complete example: Bayesian logistic regression of repurchase

Let us move on to the real problem. We model repurchase within 12 months by
$$y_i\sim\mathrm{Bernoulli}\bigl(\sigma(\eta_i)\bigr),\qquad \eta_i=\beta_0+\beta_1\,\text{offer}_i+\beta_2\,\text{Social}_i+\beta_3\,\text{Website}_i+\beta_4\,\text{age}_i,$$
where $\sigma(u)=1/(1+e^{-u})$, the Shop is the reference channel and age is **standardized** (centered, divided by its standard deviation: one unit = one standard deviation). (Logistic regression is studied in chapter 2, section 2.2; here we are interested in how to **estimate it** with a Bayesian method.) Prior: $\beta_j\sim\mathcal N(0,\,2.5^2)$ for all the coefficients, a "weakly informative" prior (6.1.6): it makes extreme odds ratios (beyond $e^{\pm 5}$) unlikely without constraining too much.

```python hide
import statsmodels.api as sm

customers = pd.read_csv("data/customers.csv")
d = customers.copy()
d["age_c"] = (d["age"] - d["age"].mean()) / d["age"].std()
X = pd.get_dummies(d[["welcome_offer", "acquisition_channel", "age_c"]], columns=["acquisition_channel"], drop_first=True, dtype=float)
X = X.rename(columns={"acquisition_channel_Social": "Social", "acquisition_channel_Website": "Website", "welcome_offer": "offer"})
X = sm.add_constant(X)
names = list(X.columns)
Xm, y = X.to_numpy(), d["repurchase_12m"].to_numpy()
print("columns:", names, "| n =", len(y), "| mean repurchase:", y.mean().round(3))
```
<!--output-->
```text
columns: ['const', 'offer', 'age_c', 'Social', 'Website'] | n = 2000 | mean repurchase: 0.509
```

```python
def log_post(beta):
    eta = Xm @ beta
    log_lik = np.sum(y * eta - np.logaddexp(0, eta))       # sum of y*eta - log(1 + exp(eta))
    log_prior = -0.5 * np.sum(beta**2) / 2.5**2            # normal prior centered at 0, standard deviation 2.5
    return log_lik + log_prior
```

```python hide
# Point of reference: the maximum likelihood estimate (statsmodels)
mle = sm.Logit(y, Xm).fit(disp=0)
print("\nlog-posterior at the MLE:", round(log_post(mle.params), 2))
```
<!--output-->
```text

log-posterior at the MLE: -1355.46
```

The **log-posterior** takes just a few lines: that is all the modeling. (The table `X` contains a column of ones, the offer, the standardized age and the indicators of the Social and Website channels; there are 2,000 customers, 50.9% of whom bought again.) To put the result in context, the point of reference is the maximum likelihood estimate, supplied by `statsmodels`. What remains is to build the chain. We use a random walk with a **multivariate Gaussian proposal** of covariance $\frac{2.38^2}{d}\hat\Sigma$, where $\hat\Sigma$ is the covariance of the coefficients estimated by maximum likelihood (the inverse of the negative Hessian of the log-likelihood, which statsmodels supplies): it is a good "first sketch" of the shape of the posterior. To be able to diagnose convergence in 6.4, we run **four chains** from dispersed starting points.

```python hide
def metropolis_multi(logp, x0, n, cov_prop, rng):
    L = np.linalg.cholesky(cov_prop)
    dim = len(x0)
    x, lp = x0.copy(), logp(x0)
    chain = np.empty((n, dim))
    accepted = 0
    for i in range(n):
        prop = x + L @ rng.standard_normal(dim)
        lpp = logp(prop)
        if np.log(rng.random()) < lpp - lp:
            x, lp = prop, lpp
            accepted += 1
        chain[i] = x
    return chain, accepted / n

dim = len(names)
cov_prop = (2.38**2 / dim) * mle.cov_params()
rng = np.random.default_rng(633)
chains, rates = [], []
for c in range(4):
    start = mle.params + rng.normal(0, 1.0, dim)                      # dispersed starting points
    ch, rt = metropolis_multi(log_post, start, n=6000, cov_prop=cov_prop, rng=rng)
    chains.append(ch)
    rates.append(rt)
chains = np.array(chains)                                             # shape (4 chains, 6000 iterations, 5 parameters)
print("acceptance rates of the 4 chains:", np.round(rates, 3), "(theoretical target ≈ 0.23 to 0.30)")
print("shape of the array of draws:", chains.shape)
```
<!--output-->
```text
acceptance rates of the 4 chains: [0.284 0.297 0.293 0.274] (theoretical target ≈ 0.23 to 0.30)
shape of the array of draws: (4, 6000, 5)
```

The acceptance rates of the four chains (0.284, 0.297, 0.293, 0.274) are close to the theoretical value. The first 1,000 iterations of each chain (the "warm-up") are discarded, which leaves $4\times5{,}000=20{,}000$ draws. Here is the posterior summary, next to maximum likelihood:

| coefficient | MLE | MLE std. error | posterior mean | posterior std. dev. | 95% credible interval | ESS |
|---|---:|---:|---:|---:|---|---:|
| constant | 0.034 | 0.100 | 0.033 | 0.098 | [−0.162, 0.227] | 1,281 |
| offer | 0.493 | 0.091 | 0.493 | 0.089 | [0.316, 0.663] | 1,276 |
| age (standardized) | −0.163 | 0.046 | −0.163 | 0.045 | [−0.256, −0.076] | 1,114 |
| Social | −0.463 | 0.116 | −0.459 | 0.113 | [−0.681, −0.232] | 1,158 |
| Website | −0.168 | 0.120 | −0.163 | 0.118 | [−0.393, 0.073] | 1,205 |

```python hide
kept = chains[:, 1000:, :]                                            # discard the warm-up
draws = kept.reshape(-1, dim)                                         # 4 x 5000 = 20,000 draws
summary = pd.DataFrame({
    "MLE": mle.params, "MLE std error": mle.bse,
    "posterior mean": draws.mean(axis=0), "posterior std dev": draws.std(axis=0),
    "cred. 2.5%": np.percentile(draws, 2.5, axis=0), "cred. 97.5%": np.percentile(draws, 97.5, axis=0),
    "ESS": [sum(ess(kept[c, :, j]) for c in range(4)) for j in range(dim)]}, index=names)
with pd.option_context("display.float_format", "{:.3f}".format, "display.width", 200):
    print(summary.round(3).to_string())
```
<!--output-->
```text
           MLE  MLE std error  posterior mean  posterior std dev  cred. 2.5%  cred. 97.5%      ESS
const    0.034          0.100           0.033              0.098      -0.162        0.227 1280.705
offer    0.493          0.091           0.493              0.089       0.316        0.663 1276.029
age_c   -0.163          0.046          -0.163              0.045      -0.256       -0.076 1114.281
Social  -0.463          0.116          -0.459              0.113      -0.681       -0.232 1158.399
Website -0.168          0.120          -0.163              0.118      -0.393        0.073 1205.256
```

The posterior means are **almost identical** to the maximum likelihood estimates, and the posterior standard deviations are almost the MLE standard errors (this is the Bernstein-von Mises theorem of 6.1.6 at work: with 2,000 observations and a wide prior, posterior and likelihood merge). The ESS values are about 1,100 to 1,300 for 20,000 draws (the ESS is only about 6% of the number of draws: the points of a random walk are strongly correlated). This is enough: the simulation error on a posterior mean is $\sigma/\sqrt{\mathrm{ESS}}\approx0.089/\sqrt{1{,}276}\approx0.0025$ for the offer coefficient, less than 3% of its posterior uncertainty. (We will come back in 6.4 to what makes an ESS "sufficient".)

The key point of the Bayesian approach is that we **now own draws from the joint posterior** of the five coefficients: anything we want to compute becomes an average over these draws, with no formula. For example, the **odds ratio** of the offer (median 1.639, 95% credible interval [1.372, 1.940]) and, above all, the **effect of the offer on the probability of repurchase** for a reference customer (acquired through the Shop, of average age): +0.120, 95% interval [+0.078, +0.161], to be compared with the raw difference in frequencies of 6.1.4 (+0.122). To get it, we simply transform each draw $(\beta_0,\beta_1)$ into $\sigma(\beta_0+\beta_1)-\sigma(\beta_0)$ and summarize the 20,000 values obtained.

```python hide
b0, b1 = draws[:, 0], draws[:, 1]
odds_ratio = np.exp(b1)
print(f"odds ratio of the offer: median {np.median(odds_ratio):.3f}, 95% credible interval [{np.percentile(odds_ratio, 2.5):.3f}, {np.percentile(odds_ratio, 97.5):.3f}]")
print(f"P(odds ratio > 1)  = {(odds_ratio > 1).mean():.4f}   |   P(odds ratio > 1.5) = {(odds_ratio > 1.5).mean():.4f}")

sigmoid = lambda u: 1 / (1 + np.exp(-u))
effect = sigmoid(b0 + b1) - sigmoid(b0)                               # change in repurchase probability (Shop, average age)
print(f"effect of the offer on the repurchase probability of a Shop customer of average age: "
      f"{effect.mean():+.3f}  95% interval [{np.percentile(effect, 2.5):+.3f}, {np.percentile(effect, 97.5):+.3f}]")

# Comparison with the raw effect of 6.1.4 (difference in frequencies)
raw = customers.groupby("welcome_offer")["repurchase_12m"].mean()
print(f"reminder: raw difference in frequencies (6.1.4) = {raw[1] - raw[0]:+.3f}")
```
<!--output-->
```text
odds ratio of the offer: median 1.639, 95% credible interval [1.372, 1.940]
P(odds ratio > 1)  = 1.0000   |   P(odds ratio > 1.5) = 0.8357
effect of the offer on the repurchase probability of a Shop customer of average age: +0.120  95% interval [+0.078, +0.161]
reminder: raw difference in frequencies (6.1.4) = +0.122
```

Here are four sentences we can now write, each with its figure: the odds ratio of the offer is about 1.6; the probability that it exceeds 1 is almost certainty; the probability that it exceeds 1.5 is 83.6%; and the effect of the offer on the repurchase probability of an average customer is about 12 points, consistent with the raw estimate of 6.1.4 (since the offer was given at random, adjusting for channel and age changes almost nothing, as expected). To finish, a chart: for each coefficient, the credible interval and the maximum likelihood confidence interval.

```python hide
fig, ax = plt.subplots(figsize=(7.6, 3.9))
y_pos = np.arange(dim)[::-1]
low = summary["cred. 2.5%"].to_numpy(); high = summary["cred. 97.5%"].to_numpy()
ax.hlines(y_pos + 0.12, low, high, color=BLUE, lw=2.4)
ax.plot(summary["posterior mean"], y_pos + 0.12, "o", color=BLUE, ms=6)
ci = mle.conf_int()
ax.hlines(y_pos - 0.12, ci[:, 0], ci[:, 1], color=ORANGE, lw=2.4)
ax.plot(mle.params, y_pos - 0.12, "s", color=ORANGE, ms=5)
ax.axvline(0, ymax=0.8, color="#898781", lw=0.8)
ax.set_yticks(y_pos)
ax.set_yticklabels(names)
ax.set_xlabel("coefficient (logit scale)")
ax.text(-1.95, 5.15, "blue: posterior (MCMC), mean and 95% credible interval", color=BLUE, fontsize=9, va="center")
ax.text(-1.95, 4.80, "orange: maximum likelihood and 95% confidence interval", color=ORANGE, fontsize=9, va="center")
ax.set_ylim(-0.6, 5.4)
ax.set_xlim(-2.0, 1.2)
plt.savefig("figures/ch06-logit-bayes.png", dpi=200, bbox_inches="tight")
plt.close()
```

![For each of the five coefficients of the logistic regression of repurchase, the 95% credible interval obtained by MCMC (blue) and the 95% maximum likelihood confidence interval (orange). The two approaches coincide almost exactly.](figures/ch06-logit-bayes.png)

> 🧪 **How good are these estimates? The simulation answers.** Since the data are simulated, we know the generator's true parameters: an effect of the offer of **+0.55** on the logit, an advantage of the Shop of +0.3 over the two other channels (so −0.3 for Social and for Website), and an effect of age of −0.015 per year. Our estimate for the offer (0.49) is **below 0.55** but compatible with it (the credible interval is about ±0.17). The effect of age (−0.163 per standard deviation, or $-0.163/10.5\approx-0.0155$ per year) recovers the programmed −0.015, and the channel intervals contain the programmed values ($-0.3$ for both Social and Website). But there is a **systematic** reason, and not just chance, why the effect of the offer is slightly underestimated: the generator uses two latent factors (taste for the products, sensitivity to service) that also influence repurchase and that our model **does not observe**. Omitting explanatory variables *attenuates* the coefficients of a logistic regression, even when those variables are independent of the offer (this is the "non-collapsibility" of the odds ratio). Let us check it on a very large sample simulated with the same kind of formula (400,000 observations, true coefficient 0.55): without the latent factors in the model, the estimated coefficient of the offer is 0.499; with them, 0.548.

```python hide
rng = np.random.default_rng(636)
N = 400_000
F1 = rng.normal(size=N)
F2 = 0.3 * F1 + np.sqrt(1 - 0.3**2) * rng.normal(size=N)         # two correlated latent factors
offer = rng.integers(0, 2, N).astype(float)
eta = -0.35 + 0.45 * F1 + 0.35 * F2 + 0.55 * offer              # true model: the offer is worth 0.55
yy = rng.binomial(1, 1 / (1 + np.exp(-eta)))
marginal = sm.Logit(yy, sm.add_constant(offer)).fit(disp=0).params[1]
conditional = sm.Logit(yy, sm.add_constant(np.c_[offer, F1, F2])).fit(disp=0).params[1]
print(f"coefficient of the offer without the latent factors: {marginal:.3f}")
print(f"coefficient of the offer with the latent factors   : {conditional:.3f}   (true: 0.55)")
```
<!--output-->
```text
coefficient of the offer without the latent factors: 0.499
coefficient of the offer with the latent factors   : 0.548   (true: 0.55)
```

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

```python hide
rng = np.random.default_rng(634)
rows = []
for rho in (0.0, 0.5, 0.9, 0.99):
    ch = gibbs_binormal(rho, 20_000, rng)[1000:]
    rows.append({"true rho": rho, "estimated correlation": round(np.corrcoef(ch.T)[0, 1], 3),
                 "std dev of X": round(ch[:, 0].std(), 3), "autocorr. lag 1 of X": round(autocorr(ch[:, 0], 1)[1], 3),
                 "ESS of X (out of 19,000)": round(ess(ch[:, 0]))})
print(pd.DataFrame(rows).to_string(index=False))
```
<!--output-->
```text
 true rho  estimated correlation  std dev of X  autocorr. lag 1 of X  ESS of X (out of 19,000)
     0.00                 -0.003         0.997                -0.006                     19000
     0.50                  0.493         1.001                 0.246                     11638
     0.90                  0.902         1.003                 0.816                      1966
     0.99                  0.990         1.011                 0.980                       177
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

```python hide
buyers = customers[(customers["acquisition_channel"] == "Shop") & (customers["average_order"] > 0)]
ly = np.log(buyers["average_order"].to_numpy())
n_l, ybar = len(ly), ly.mean()
mu0, tau0sq, a0, b0 = 4.0, 10.0**2, 0.01, 0.01

def gibbs_normal(n_iter, rng, mu_init, prec_init):
    mu, prec = mu_init, prec_init
    out = np.empty((n_iter, 2))
    for i in range(n_iter):
        v = 1 / (1 / tau0sq + n_l * prec)
        m = v * (mu0 / tau0sq + prec * n_l * ybar)
        mu = rng.normal(m, np.sqrt(v))
        prec = rng.gamma(a0 + n_l / 2, 1 / (b0 + 0.5 * np.sum((ly - mu) ** 2)))
        out[i] = (mu, 1 / np.sqrt(prec))                          # keep mu and sigma
    return out

rng = np.random.default_rng(635)
g = gibbs_normal(11_000, rng, mu_init=0.0, prec_init=1.0)[1000:]    # deliberately very bad start
mu_s, sig_s = g[:, 0], g[:, 1]

h = stats.t.ppf(0.975, n_l - 1) * ly.std(ddof=1) / np.sqrt(n_l)
print(f"{n_l} buyers; mean of the log order value {ybar:.4f}; sample standard deviation {ly.std(ddof=1):.4f}")
print(f"Gibbs: mu    mean {mu_s.mean():.4f}  95% interval [{np.percentile(mu_s, 2.5):.4f}, {np.percentile(mu_s, 97.5):.4f}]")
print(f"       sigma mean {sig_s.mean():.4f}  95% interval [{np.percentile(sig_s, 2.5):.4f}, {np.percentile(sig_s, 97.5):.4f}]")
print(f"classical (Student): 95% CI of mu [{ybar - h:.4f}, {ybar + h:.4f}]")
print(f"posterior correlation between mu and sigma: {np.corrcoef(mu_s, sig_s)[0, 1]:.3f}")
print(f"ESS of mu: {ess(mu_s):.0f}, ESS of sigma: {ess(sig_s):.0f}  (out of {len(mu_s)} draws)")
```
<!--output-->
```text
449 buyers; mean of the log order value 4.2183; sample standard deviation 0.3758
Gibbs: mu    mean 4.2182  95% interval [4.1838, 4.2529]
       sigma mean 0.3766  95% interval [0.3525, 0.4023]
classical (Student): 95% CI of mu [4.1834, 4.2532]
posterior correlation between mu and sigma: -0.001
ESS of mu: 10000, ESS of sigma: 9629  (out of 10000 draws)
```

These results agree with the classical Student calculation (interval for $\mu$: [4.1834, 4.2532]). The ESS values (10,000 for $\mu$ and 9,629 for $\sigma$, out of 10,000 draws) are very close to the number of draws: here $\mu$ and $\sigma$ are almost independent in the posterior (correlation close to 0), so Gibbs is nearly perfect. And we can finally compare with the truth: the generator combines a noise of 0.35, the effect of the latent factor $F_1$ (standard deviation 0.12) and that of age ($0.008\times10.5\approx0.084$), for a total standard deviation of $\sqrt{0.35^2+0.12^2+0.084^2}\approx0.379$, and a mean log order value of 4.22 for the Shop. The posterior contains both.

### 6.3.7 In practice: PyMC, Stan and HMC (not run)

In real projects, we do not write our samplers by hand. The libraries **PyMC** (Python) and **Stan** (a dedicated language, accessible from Python, R, etc.) let you describe the model and take care of the inference. They use a method far more powerful than the random walk: **Hamiltonian Monte Carlo** (HMC), and its adaptive variant NUTS. The idea: instead of proposing a step at random, we **simulate the motion of a ball** rolling on the surface $-\log\pi(\theta)$, using the **gradient** of $\log\pi$ (volume I, section 1.2); it travels far, in the right direction, and the proposals are accepted most of the time. In high dimension, the gap in efficiency with the random walk is considerable.

> ⚠️ **Not run.** PyMC and Stan **are not installed** in the environment used to write this book. The two blocks of code below are therefore **shown without having been run**; their expected result is that of section 6.3.5 (same model, same priors), but we could not check it here.

```python noexec
import pymc as pm

with pm.Model() as model:
    beta = pm.Normal("beta", mu=0, sigma=2.5, shape=5)           # the same prior as in 6.3.5
    eta = pm.math.dot(Xm, beta)
    pm.Bernoulli("repurchase", logit_p=eta, observed=y)
    trace = pm.sample(2000, tune=1000, chains=4, random_seed=1)  # NUTS by default
```

```text noexec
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
